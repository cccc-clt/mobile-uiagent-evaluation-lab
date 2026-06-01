"""
Mobile UIAgent Evaluation Lab — 首页 Dashboard
"""
import pandas as pd
import plotly.express as px
import streamlit as st

from utils.config import ERROR_NONE, error_display
from utils.data_loader import load_agents, load_evaluation_records, load_tasks
from utils.ui_theme import (
    inject_custom_css,
    render_jd_alignment,
    render_kpi_cards,
    render_narrative_cards,
    render_product_banner,
    render_section,
    render_sidebar_info,
)

st.set_page_config(
    page_title="Mobile UIAgent Evaluation Lab",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()
render_sidebar_info()

render_product_banner(
    title_en="Mobile UIAgent Evaluation Lab",
    subtitle_en="Phone Agent Evaluation · Case Design · Competitive Analysis · Product Metrics",
    description_zh="手机智能操控 Agent 的任务评测、Case 分析与产品指标体系 — 面向小米 UIAgent 产品实习方向",
    tags=["评测集设计", "效果验收", "竞品洞察", "指标体系", "作品集 Demo"],
)

render_jd_alignment()

render_narrative_cards()

st.divider()

tasks = load_tasks()
records = load_evaluation_records()
agents = load_agents()
agent_map = {a["agent_id"]: a["display_name"] for a in agents}
tasks_df = pd.DataFrame(tasks)

total_tasks = len(tasks)
success_rate = records["success"].mean() * 100 if len(records) else 0.0
avg_duration = records["duration_sec"].mean() if len(records) else 0.0
failed = records[~records["success"]]
failed_errors = failed[
    failed["error_type"].notna()
    & (failed["error_type"] != ERROR_NONE)
    & (failed["error_type"] != "无")
]["error_type"].value_counts()
top_error = (
    error_display(failed_errors.index[0])
    if len(failed_errors) > 0
    else "—"
)

if "task_category" in records.columns:
    cross_df = records[records["task_category"] == "跨 App 多步骤任务"]
    cross_rate = cross_df["success"].mean() * 100 if len(cross_df) > 0 else 0.0
else:
    cross_rate = 0.0

render_section("核心指标一览", "125 条历史评测记录的数据摘要 — 点击侧边栏页面查看详细分析")
render_kpi_cards([
    {"label": "总任务数", "value": str(total_tasks), "hint": "评测 Case 总量"},
    {"label": "平均成功率", "value": f"{success_rate:.1f}%", "hint": "Task Completion Rate"},
    {"label": "平均完成时长", "value": f"{avg_duration:.1f}s", "hint": "Average Completion Time"},
    {"label": "跨 App 任务成功率", "value": f"{cross_rate:.1f}%", "hint": "Cross-App Task Success Rate"},
    {"label": "主要错误类型", "value": top_error[:18] + ("…" if len(str(top_error)) > 18 else ""), "hint": "失败样本 Top1"},
])

st.divider()

render_section("手机智能操控 · 任务分类分布", "7 类场景覆盖从简单查询到跨 App 协作的完整用户旅程")
if "task_category" in tasks_df.columns and len(tasks_df) > 0:
    cat_counts = tasks_df["task_category"].value_counts().reset_index()
    cat_counts.columns = ["任务分类", "Case 数"]
    fig_cat = px.bar(
        cat_counts,
        x="任务分类",
        y="Case 数",
        color_discrete_sequence=["#FF6900"],
        text="Case 数",
    )
    fig_cat.update_traces(textposition="outside")
    fig_cat.update_layout(height=340, xaxis_tickangle=-20, showlegend=False)
    st.plotly_chart(fig_cat, width="stretch")
else:
    st.info("暂无任务 Case 数据，请检查 data/tasks.json。")

col_l, col_r = st.columns(2)

with col_l:
    render_section("各 Agent 任务成功率", "Task Completion Rate — 核心效果验收指标")
    if len(records) > 0:
        by_agent = records.groupby("agent_id")["success"].mean().reset_index()
        by_agent["Agent"] = by_agent["agent_id"].map(agent_map).fillna(by_agent["agent_id"])
        fig_success = px.bar(
            by_agent,
            x="Agent",
            y="success",
            labels={"success": "成功率"},
            color="success",
            color_continuous_scale=["#e74c3c", "#FF6900", "#27ae60"],
            range_color=[0, 1],
        )
        fig_success.update_layout(yaxis_tickformat=".0%", showlegend=False, height=360)
        st.plotly_chart(fig_success, width="stretch")
    else:
        st.info("暂无评测记录。")

with col_r:
    render_section("各 Agent 平均完成时长", "单位：秒")
    if len(records) > 0:
        by_dur = records.groupby("agent_id")["duration_sec"].mean().reset_index()
        by_dur["Agent"] = by_dur["agent_id"].map(agent_map).fillna(by_dur["agent_id"])
        fig_dur = px.bar(
            by_dur, x="Agent", y="duration_sec",
            labels={"duration_sec": "平均耗时(秒)"},
            color_discrete_sequence=["#FF6900"],
        )
        fig_dur.update_layout(height=360, showlegend=False)
        st.plotly_chart(fig_dur, width="stretch")
    else:
        st.info("暂无评测记录。")

render_section("错误类型分布", "失败 Case 归因分布 — 高频错误类型决定下一轮产品优化优先级")
err_df = records[
    records["error_type"].notna()
    & (records["error_type"] != ERROR_NONE)
    & (records["error_type"] != "无")
]["error_type"].value_counts().reset_index()
err_df.columns = ["error_type", "count"]
if len(err_df) > 0:
    err_df["标签"] = err_df["error_type"].map(lambda x: error_display(x))
    fig_pie = px.pie(err_df, names="标签", values="count", hole=0.45)
    fig_pie.update_layout(height=380, showlegend=True)
    st.plotly_chart(fig_pie, width="stretch")
else:
    st.info("当前暂无失败样本。")

render_section("任务分类 × Agent 成功率热力图", "识别薄弱场景组合 — 红色区域是产品改进的优先战场")
heat_col = "task_category" if "task_category" in records.columns else "task_type"
if len(records) > 0 and heat_col in records.columns:
    type_agent = records.groupby([heat_col, "agent_id"])["success"].mean().unstack(fill_value=0)
    type_agent.columns = [agent_map.get(c, c) for c in type_agent.columns]
    fig_heat = px.imshow(
        type_agent,
        labels=dict(x="Agent", y="任务分类", color="成功率"),
        color_continuous_scale="RdYlGn",
        aspect="auto",
    )
    fig_heat.update_layout(height=400)
    st.plotly_chart(fig_heat, width="stretch")
else:
    st.info("暂无可绘制的热力图数据。")
