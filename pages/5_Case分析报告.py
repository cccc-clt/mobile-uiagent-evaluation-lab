"""Case 分析报告页面。"""
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.config import (
    DIFFICULTIES,
    ERROR_TYPES,
    ERROR_NONE,
    HAS_OPENAI_API_KEY,
    TASK_CATEGORIES,
)
from utils.data_loader import load_agents, load_evaluation_records, normalize_evaluation_records
from utils.report_generator import generate_product_recommendations, generate_summary
from utils.ui_theme import (
    inject_custom_css,
    render_kpi_cards,
    render_page_header,
    render_section,
    render_sidebar_info,
)

st.set_page_config(page_title="Case 分析报告", page_icon="📈", layout="wide")
inject_custom_css()
render_sidebar_info()
render_page_header(
    "Case 分析报告",
    "",
    intro=(
        "评测数据的价值不在于数字本身，而在于它能告诉你「下一步该优化什么」。"
        "本页将失败 Case 自动转化为结构化的产品优化建议：问题现象 → 根本原因 → 改进方案 → 指标验证方式，"
        "形成从数据到决策的完整闭环。"
        "这是产品经理在效果复盘会上应该能做到的事情。"
    ),
)

records = load_evaluation_records()
agents = load_agents()
agent_map = {a["agent_id"]: a["display_name"] for a in agents}
records["agent_name"] = records["agent_id"].map(agent_map).fillna(records["agent_id"])

if st.session_state.get("session_records"):
    extra = normalize_evaluation_records(pd.DataFrame(st.session_state["session_records"]))
    extra["agent_name"] = extra["agent_id"].map(agent_map).fillna(extra["agent_id"])
    records = pd.concat([records, extra], ignore_index=True)

err_filter = [ERROR_NONE, "无"] + list(ERROR_TYPES)

render_section("数据筛选", "聚焦特定 Agent、场景或错误类型，让分析结论更有针对性")
f1, f2, f3, f4 = st.columns(4)
agent_choices = list(agent_map.values()) or sorted(records["agent_name"].dropna().unique().tolist())
with f1:
    sel_agents = st.multiselect("Agent", agent_choices, default=agent_choices)
with f2:
    sel_cats = st.multiselect("任务分类", TASK_CATEGORIES, default=TASK_CATEGORIES)
with f3:
    sel_diff = st.multiselect("难度", DIFFICULTIES, default=DIFFICULTIES)
with f4:
    sel_err = st.multiselect("错误类型", err_filter, default=err_filter)

d1, d2 = st.columns(2)
valid_dates = records["simulated_at"].dropna()
default_start = valid_dates.min().date() if len(valid_dates) else date.today()
default_end = valid_dates.max().date() if len(valid_dates) else date.today()
with d1:
    start = st.date_input("开始日期", default_start)
with d2:
    end = st.date_input("结束日期", default_end)

filtered = records[
    records["agent_name"].isin(sel_agents)
    & records["difficulty"].isin(sel_diff)
    & records["error_type"].isin(sel_err)
]
if "task_category" in filtered.columns:
    filtered = filtered[filtered["task_category"].isin(sel_cats)]
filtered = filtered[
    filtered["simulated_at"].notna()
    & (filtered["simulated_at"].dt.date >= start)
    & (filtered["simulated_at"].dt.date <= end)
]

cross_sub = filtered[filtered["task_category"] == "跨 App 多步骤任务"] if "task_category" in filtered.columns else filtered.iloc[0:0]
cross_pct = cross_sub["success"].mean() * 100 if len(cross_sub) > 0 else 0

render_kpi_cards([
    {"label": "评测记录数", "value": str(len(filtered))},
    {"label": "平均成功率", "value": f"{filtered['success'].mean() * 100:.1f}%" if len(filtered) else "—", "hint": "Task Completion Rate"},
    {"label": "平均完成时长", "value": f"{filtered['duration_sec'].mean():.1f}s" if len(filtered) else "—"},
    {"label": "跨 App 成功率", "value": f"{cross_pct:.1f}%" if len(cross_sub) else "—"},
    {"label": "步骤准确率均值", "value": f"{filtered['step_accuracy'].mean():.0f}" if len(filtered) and "step_accuracy" in filtered.columns else "—", "hint": "Step Accuracy"},
])

if len(filtered) > 0:
    render_section("效果跟踪趋势", "Task Completion Rate 随时间变化")
    trend = filtered.groupby(filtered["simulated_at"].dt.date)["success"].mean().reset_index()
    trend.columns = ["日期", "成功率"]
    fig = px.area(trend, x="日期", y="成功率", markers=True, color_discrete_sequence=["#FF6900"])
    fig.update_layout(yaxis_tickformat=".0%", height=320)
    st.plotly_chart(fig, width="stretch")

render_section("评测明细")
show_cols = [c for c in [
    "record_id", "task_id", "agent_name", "task_category", "difficulty",
    "success", "step_count", "duration_sec", "error_type", "simulated_at",
] if c in filtered.columns]
st.dataframe(filtered[show_cols], width="stretch", hide_index=True)

st.divider()
render_section("智能分析输出", "从数据到结论 — 产品优化建议应该能直接写进 PRD 或复盘文档")
c_btn1, c_btn2 = st.columns(2)
use_llm = st.checkbox(
    "真实 LLM 分析模式（检测到 OPENAI_API_KEY 后可用）",
    value=False,
    disabled=not HAS_OPENAI_API_KEY,
    help="默认关闭，不会自动调用外部 API。未配置 Key 时使用规则生成的 Mock 分析文本。",
)
if HAS_OPENAI_API_KEY:
    st.caption("已检测到 OPENAI_API_KEY，可手动启用 LLM 润色；默认仍使用本地规则分析。")
else:
    st.caption("未检测到 OPENAI_API_KEY，当前使用本地 Mock / 规则分析，部署环境可完整展示。")

with c_btn1:
    gen_summary = st.button("生成产品分析总结", type="primary", width="stretch")
with c_btn2:
    gen_rec = st.button("生成产品优化建议", width="stretch")

if gen_summary:
    label = sel_agents[0] if len(sel_agents) == 1 else "所选 Agent"
    st.markdown("##### 分析总结")
    st.markdown(generate_summary(filtered, agent_label=label, use_llm=use_llm))

if gen_rec:
    rec = generate_product_recommendations(filtered)
    st.markdown("##### 产品优化建议")
    for title, key in [
        ("发现的问题", "problems"),
        ("可能原因", "causes"),
        ("产品改进方案", "improvements"),
        ("指标验证方式", "metric_validation"),
    ]:
        st.markdown(f"**{title}**")
        for item in rec[key]:
            st.markdown(f"- {item}")
