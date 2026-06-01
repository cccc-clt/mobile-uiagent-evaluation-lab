"""评测指标体系页面。"""
import streamlit as st

from utils.data_loader import load_error_taxonomy, load_metrics_framework
from utils.ui_theme import inject_custom_css, render_page_header, render_section, render_sidebar_info

st.set_page_config(page_title="评测指标体系", page_icon="📊", layout="wide")
inject_custom_css()
render_sidebar_info()
render_page_header(
    "评测指标体系",
    "",
    intro=(
        "指标体系决定了「我们在优化什么」。没有清晰的指标定义，"
        "版本迭代就没有方向，需求评审就无法对齐，效果验收就成了主观判断。"
        "本页将 UIAgent 的能力拆解为 8 项可量化的产品指标，"
        "并建立 8 类错误 Taxonomy 用于失败归因 — 这是评测体系从「有没有」走向「好不好」的关键一步。"
    ),
)

st.info(
    "**产品落地路径**：需求评审 → 对齐指标口径 → 开发完成跑评测集 → "
    "用 Task Completion Rate 做效果验收 → 按周跟踪 Step Accuracy / Safety Risk Rate → "
    "Case 分析报告驱动下一轮优先级排序。"
)

metrics = load_metrics_framework()
render_section("一级产品指标", f"共 {len(metrics)} 项 · 每项指标都能回答一个明确的产品问题")

if metrics:
    tabs = st.tabs([f"{m.get('name_zh', m.get('id', '未命名指标'))}" for m in metrics])
    for tab, m in zip(tabs, metrics):
        with tab:
            st.markdown(f"#### {m.get('name_en', '—')}")
            st.markdown(f"**{m.get('name_zh', '—')}**")
            w = m.get("weight", 0)
            st.progress(min(1.0, w / 0.15), text=f"权重参考 {w:.0%}")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**指标定义**")
                st.write(m.get("definition", "—"))
                st.markdown("**计算方式**")
                st.code(m.get("formula", "—"))
            with c2:
                st.markdown("**典型场景**")
                st.write(m.get("scenarios", "—"))
                st.markdown("**岗位能力对应**")
                st.write(m.get("jd_relevance", "—"))
else:
    st.warning("暂无指标体系数据，请检查 data/metrics_framework.json。")

st.divider()
render_section("错误类型体系", "失败不只是「失败了」— 归因到 8 类可操作的错误类型，才能找到产品改进方向")
errors = load_error_taxonomy()
for e in errors:
    with st.expander(f"{e.get('name_zh', '未命名错误')} · {e.get('name_en', '—')}"):
        st.markdown(f"**定义**：{e.get('definition', '—')}")
        st.markdown(f"**典型场景**：{e.get('typical_scenario', '—')}")
        st.markdown(f"**关联指标**：{', '.join(e.get('related_metrics', []))}")

render_section("指标 × 任务分类映射", "不同场景的评测重点不同 — 聚焦才能让指标有实际意义")
st.markdown(
    """
| 任务分类 | 重点指标 |
|----------|----------|
| 单 App 信息查询 / 操作执行 | Intent Understanding Rate、Step Accuracy |
| 跨 App 多步骤任务 | Cross-App Task Success Rate |
| 系统设置 / 内容发送 | User Confirmation Count、Safety Risk Rate |
| 异常处理类任务 | Error Recovery Rate |
"""
)
