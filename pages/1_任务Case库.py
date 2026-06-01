"""任务 Case 库页面。"""
import pandas as pd
import streamlit as st

from utils.config import DIFFICULTIES, TASK_CATEGORIES
from utils.data_loader import load_tasks
from utils.ui_theme import (
    inject_custom_css,
    render_kpi_cards,
    render_page_header,
    render_section,
    render_sidebar_info,
)

st.set_page_config(page_title="任务 Case 库", page_icon="📋", layout="wide")
inject_custom_css()
render_sidebar_info()
render_page_header(
    "任务 Case 库",
    "",
    intro=(
        "评测 Case 是评测体系的核心载体。一条好的 Case 必须明确四件事：「用户说了什么」「成功的标准是什么」"
        "「涉及哪些 App」「预期需要几步」——模糊的 Case 会导致评测结果无法解释，也无法驱动产品改进。"
        "本页提供 43 条覆盖手机操控 7 类核心场景的标准化 Case，每条都有可验证的成功标准与错误归因标签。"
    ),
)

tasks = load_tasks()
df = pd.DataFrame(tasks)

if df.empty:
    st.warning("暂无任务 Case 数据，请检查 data/tasks.json。")
    st.stop()

required_cols = [
    "task_id",
    "task_name",
    "difficulty",
    "app_context",
    "user_intent",
    "expected_steps",
    "success_criteria",
]
missing_cols = [col for col in required_cols if col not in df.columns]
if missing_cols:
    st.error(f"任务数据缺少必要字段：{', '.join(missing_cols)}")
    st.stop()

if "task_category" in df.columns:
    cat_counts = df["task_category"].value_counts()
    render_section("任务分类覆盖", "7 类场景从简单到复杂，难度越高对 Agent 跨 App 协调与上下文记忆要求越高")
    render_kpi_cards([
        {"label": cat, "value": str(int(cat_counts.get(cat, 0)))}
        for cat in TASK_CATEGORIES
    ])

st.divider()
render_section("筛选与浏览")

f1, f2, f3 = st.columns(3)
with f1:
    sel_cats = st.multiselect("任务分类", TASK_CATEGORIES, default=TASK_CATEGORIES)
with f2:
    sel_diff = st.multiselect("难度", DIFFICULTIES, default=DIFFICULTIES)
with f3:
    keyword = st.text_input("关键词", placeholder="应用名 / 用户意图")

filtered = df[df["difficulty"].isin(sel_diff)].copy()
if "task_category" in filtered.columns:
    filtered = filtered[filtered["task_category"].isin(sel_cats)]
if keyword:
    kw = keyword.strip()
    filtered = filtered[
        filtered["app_context"].str.contains(kw, case=False, na=False)
        | filtered["user_intent"].str.contains(kw, case=False, na=False)
        | filtered["task_name"].str.contains(kw, case=False, na=False)
    ]

st.caption(f"当前展示 **{len(filtered)}** / {len(df)} 条 Case")

display_cols = [c for c in [
    "task_id", "task_name", "task_category", "difficulty", "app_context", "expected_steps",
] if c in filtered.columns]
st.dataframe(filtered[display_cols], width="stretch", hide_index=True)

render_section("Case 详情", "展开查看用户意图与成功标准")
for _, row in filtered.iterrows():
    cat = row.get("task_category", "—")
    with st.expander(f"{row['task_id']} · {row['task_name']}"):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**任务分类**：{cat}")
            st.markdown(f"**难度**：{row['difficulty']}")
            st.markdown(f"**预期步骤**：{row['expected_steps']}")
        with c2:
            if "task_type" in row:
                st.markdown(f"**场景标签**：{row['task_type']}")
            st.markdown(f"**应用上下文**：{row['app_context']}")
        st.markdown(f"**用户意图**：{row['user_intent']}")
        st.markdown(f"**成功标准**：{row['success_criteria']}")
