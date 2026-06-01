"""竞品分析页面 — 产品调研报告风格。"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import load_competitors
from utils.ui_theme import inject_custom_css, render_page_header, render_section, render_sidebar_info

st.set_page_config(page_title="竞品分析", page_icon="⚔️", layout="wide")
inject_custom_css()
render_sidebar_info()
render_page_header(
    "竞品分析报告",
    "",
    intro=(
        "理解竞品不只是「谁比谁好」——而是识别行业技术路线的分叉点，"
        "找到对自身产品的差异化启示。"
        "手机 UIAgent 是一个高速演进的战场：桌面 Agent 感知能力成熟但移动端空白，"
        "通用 Agent 工具能力强但缺乏手机系统适配。"
        "本页从 7 个能力维度系统对比 5 款主流 AI Agent，输出对小米 UIAgent 的产品策略建议。"
    ),
)

data = load_competitors()
dimensions = data.get("dimensions", [])
competitors = data.get("competitors", [])

render_section("行业趋势判断", "2024–2025 移动端 AI Agent 的关键演进节点")
st.info(data.get("industry_summary", ""))
if not dimensions or not competitors:
    st.warning("暂无竞品分析数据，请检查 data/competitors.json。")
    st.stop()

render_section("竞品能力矩阵", "1–5 分 · 分数越高表示能力越强")
rows = []
for c in competitors:
    row = {"产品": c["name"]}
    for d in dimensions:
        row[d] = c["scores"].get(d, 0)
    rows.append(row)
matrix_df = pd.DataFrame(rows).set_index("产品")
st.dataframe(
    matrix_df.style.background_gradient(cmap="RdYlGn", axis=None, vmin=1, vmax=5),
    width="stretch",
)

st.divider()
render_section("竞品能力雷达图", "支持多产品叠加对比")
selected = st.multiselect(
    "选择对比产品",
    [c["name"] for c in competitors],
    default=[c["name"] for c in competitors[:3]],
    label_visibility="collapsed",
)

fig = go.Figure()
colors = ["#FF6900", "#3498db", "#9b59b6", "#27ae60", "#e74c3c"]
for i, c in enumerate(competitors):
    if c["name"] not in selected:
        continue
    vals = [c["scores"].get(d, 0) for d in dimensions]
    if vals:
        fig.add_trace(go.Scatterpolar(
            r=vals + [vals[0]],
            theta=dimensions + [dimensions[0]],
            name=c["name"],
            fill="toself",
            opacity=0.55,
            line_color=colors[i % len(colors)],
        ))
fig.update_layout(
    polar=dict(radialaxis=dict(range=[0, 5], dtick=1)),
    height=500,
    legend=dict(orientation="h", yanchor="bottom", y=-0.15),
)
st.plotly_chart(fig, width="stretch")

st.divider()
render_section("产品洞察", "每款产品的技术路线定位与对小米 UIAgent 差异化策略的启发")

for c in competitors:
    with st.container(border=True):
        st.markdown(f"#### {c['name']}")
        if c.get("industry_trend"):
            st.caption(f"技术路线：{c['industry_trend']}")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("**核心优势**")
            for s in c.get("core_strengths", []):
                st.markdown(f"- {s}")
        with col2:
            st.markdown("**主要短板**")
            for w in c.get("main_weaknesses", []):
                st.markdown(f"- {w}")
        with col3:
            st.markdown("**对小米 UIAgent 的启发**")
            st.markdown(c.get("xiaomi_insight", c.get("summary", "—")))

st.divider()
render_section("调研结论摘要", "这是给小米 UIAgent 产品团队的策略备忘录，不是泛化的市场分析")
st.markdown(
    """
- **桌面 Agent**（如 Claude Computer Use）在 UI 感知与截图理解上最成熟，但移动端生态适配几乎为零——这是小米的机会窗口。
- **通用 Agent**（ChatGPT / Manus）工具调用和多步骤规划能力强，但缺乏手机系统级权限与安全确认机制，在中文生活服务场景表现有明显短板。
- **国内 App 生态熟悉度**（豆包、小爱）是差异化护城河：外资产品在订单查询、骑手联系、外卖改备注等典型场景的表现远不如中文原生 Agent。
- **小米 UIAgent 差异化方向**：深度打通 HyperOS 系统 API（而非依赖截图）、提升跨 App 上下文稳定性、建立敏感操作确认机制、构建可观测的评测闭环。
"""
)
st.caption("评分为方法论演示，基于公开资料与产品体验归纳，非厂商官方数据。")
st.caption("评分为方法论演示，基于公开资料与产品体验归纳，非厂商官方数据。")
