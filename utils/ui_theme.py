"""Streamlit 共用样式与布局组件 — 作品集 Demo 风格。"""
import streamlit as st

from utils.config import PRIMARY_COLOR, SECONDARY_COLOR


def inject_custom_css() -> None:
    st.markdown(
        f"""
        <style>
        .product-banner {{
            background: linear-gradient(120deg, {SECONDARY_COLOR} 0%, #1b2838 45%, #2d1f3d 100%);
            padding: 2.2rem 2.8rem;
            border-radius: 20px;
            margin-bottom: 1.25rem;
            color: #fff;
            box-shadow: 0 8px 32px rgba(26,26,46,0.18);
        }}
        .product-banner .title-en {{
            font-size: 1.75rem;
            font-weight: 700;
            margin: 0 0 0.25rem 0;
            letter-spacing: -0.02em;
        }}
        .product-banner .title-sub {{
            font-size: 1rem;
            color: #c8d0e0;
            margin: 0 0 0.75rem 0;
            font-weight: 400;
        }}
        .product-banner .title-zh {{
            font-size: 1.05rem;
            color: #f0f0f0;
            margin: 0;
            line-height: 1.6;
            border-left: 3px solid {PRIMARY_COLOR};
            padding-left: 1rem;
        }}
        .tag-pill {{
            display: inline-block;
            background: {PRIMARY_COLOR};
            color: white;
            padding: 0.25rem 0.85rem;
            border-radius: 20px;
            font-size: 0.8rem;
            margin-right: 0.45rem;
            margin-top: 0.65rem;
        }}
        .kpi-card {{
            background: #ffffff;
            border: 1px solid #e8ecf4;
            border-radius: 14px;
            padding: 1.1rem 1.25rem;
            box-shadow: 0 2px 12px rgba(0,0,0,0.04);
            min-height: 100px;
        }}
        .kpi-card .kpi-label {{
            font-size: 0.82rem;
            color: #666;
            margin: 0 0 0.35rem 0;
        }}
        .kpi-card .kpi-value {{
            font-size: 1.65rem;
            font-weight: 700;
            color: {SECONDARY_COLOR};
            margin: 0;
        }}
        .kpi-card .kpi-hint {{
            font-size: 0.75rem;
            color: #999;
            margin: 0.35rem 0 0 0;
        }}
        .page-intro {{
            background: linear-gradient(90deg, #fff8f3 0%, #f8f9fc 100%);
            border-left: 4px solid {PRIMARY_COLOR};
            padding: 1rem 1.25rem;
            border-radius: 0 12px 12px 0;
            margin-bottom: 1.25rem;
        }}
        .page-intro p {{ margin: 0; color: #444; line-height: 1.65; font-size: 0.95rem; }}
        .jd-card {{
            background: #f8f9fc;
            border-radius: 12px;
            padding: 1rem 1.2rem;
            border-top: 3px solid {PRIMARY_COLOR};
            min-height: 130px;
        }}
        .jd-card h4 {{ margin: 0 0 0.5rem 0; color: {SECONDARY_COLOR}; font-size: 0.92rem; }}
        .jd-card p {{ margin: 0; color: #444; font-size: 0.86rem; line-height: 1.55; }}
        .step-card {{
            background: #fafbfe;
            border: 1px solid #e4e8f0;
            border-radius: 12px;
            padding: 0.9rem 1.1rem;
            margin-bottom: 0.65rem;
        }}
        .step-card.done {{ border-left: 4px solid #27ae60; }}
        .step-card.fail {{ border-left: 4px solid #e74c3c; }}
        .step-card.pending {{ border-left: 4px solid #bdc3c7; }}
        .step-card .step-title {{ font-weight: 600; color: {SECONDARY_COLOR}; margin: 0 0 0.35rem 0; }}
        .step-card .step-body {{ margin: 0; color: #555; font-size: 0.88rem; }}
        .insight-box {{
            background: #fff;
            border: 1px solid #eee;
            border-radius: 12px;
            padding: 1rem;
            margin-bottom: 0.5rem;
        }}
        div[data-testid="stMetric"] {{
            background: #f8f9fc;
            padding: 0.85rem;
            border-radius: 10px;
        }}
        .block-container {{ padding-top: 1.25rem; max-width: 1200px; }}
        h3 {{ color: {SECONDARY_COLOR}; font-weight: 600; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_product_banner(
    title_en: str = "Mobile UIAgent Evaluation Lab",
    subtitle_en: str = "A Product Evaluation Platform for Mobile AI Agents",
    description_zh: str = "面向手机智能操控 Agent 的任务评测、竞品分析与产品指标平台",
    tags: list[str] | None = None,
) -> None:
    tags_html = ""
    if tags:
        tags_html = "".join(f'<span class="tag-pill">{t}</span>' for t in tags)
    st.markdown(
        f"""
        <div class="product-banner">
            <p class="title-en">{title_en}</p>
            <p class="title-sub">{subtitle_en}</p>
            <p class="title-zh">{description_zh}</p>
            {tags_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_cards(items: list[dict]) -> None:
    """卡片式 KPI：items = [{label, value, hint?}]"""
    if not items:
        return
    n = len(items)
    cols = st.columns(n)
    for col, item in zip(cols, items):
        hint = item.get("hint", "")
        hint_html = f'<p class="kpi-hint">{hint}</p>' if hint else ""
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <p class="kpi-label">{item['label']}</p>
                    <p class="kpi-value">{item['value']}</p>
                    {hint_html}
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_page_intro(value: str) -> None:
    """页面顶部产品价值说明。"""
    st.markdown(f'<div class="page-intro"><p>{value}</p></div>', unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str, intro: str | None = None) -> None:
    st.markdown(f"## {title}")
    if intro:
        render_page_intro(intro)
    else:
        st.caption(subtitle)
    st.divider()


def render_section(title: str, caption: str | None = None) -> None:
    st.markdown(f"### {title}")
    if caption:
        st.caption(caption)


def render_jd_alignment() -> None:
    render_section("能力与岗位匹配", "本项目模块如何对应 UIAgent 产品实习能力要求")
    cards = [
        ("手机智能操控场景", "7 类任务 Case + 模拟评测，覆盖评测集设计与 Case 分析。"),
        ("竞品与行业趋势", "竞品矩阵、雷达对比、产品洞察，支撑调研报告输出。"),
        ("评测体系与验收", "8 项产品指标 + 错误 taxonomy，支撑效果验收与跟踪。"),
        ("需求到落地闭环", "Case → 指标 → 报告 → 优化建议，呈现产品经理工作流。"),
    ]
    cols = st.columns(4)
    for col, (t, body) in zip(cols, cards):
        with col:
            st.markdown(
                f'<div class="jd-card"><h4>{t}</h4><p>{body}</p></div>',
                unsafe_allow_html=True,
            )


def render_narrative_cards() -> None:
    """首页产品三问叙事卡片 — 让面试官 30 秒理解项目价值。"""
    render_section(
        "为什么做这个项目",
        "三个核心问题，构成 UIAgent 评测体系的产品逻辑",
    )
    col1, col2, col3 = st.columns(3)
    cards = [
        (
            "❓ 为什么 UIAgent 需要评测体系",
            "UIAgent 的输出是面向意图的行为链，而非确定性代码。"
            "没有评测体系，「这个版本好不好」就无法量化——"
            "团队不知道该优化什么，产品无法定义上线标准，"
            "失败也只能看到现象而找不到根因。",
        ),
        (
            "🤔 手机操控 Agent 的核心难点",
            "移动端 UI 频繁变动，App 更新导致元素漂移；"
            "跨 App 时上下文容易断裂；"
            "安全敏感操作（付款 / 删除）需判断是否主动确认；"
            "中文口语指令歧义多，「完成」的标准因场景而异。",
        ),
        (
            "💡 失败 Case 如何驱动产品优化",
            "失败不只是标记「失败了」，而是归因到 8 类错误类型。"
            "错误类型 → 根本原因（理解层 / 操作层）"
            "→ 产品改进方案 → 用哪个指标验证改善效果。"
            "这就是 Case 分析驱动产品迭代的完整闭环。",
        ),
    ]
    for col, (title, body) in zip([col1, col2, col3], cards):
        with col:
            st.markdown(
                f'<div class="jd-card"><h4>{title}</h4><p>{body}</p></div>',
                unsafe_allow_html=True,
            )


def render_execution_pipeline(task: dict, result: dict) -> None:
    """五步任务执行过程（产品叙事）。"""
    success = result.get("success", False)
    steps_raw = result.get("steps", [])
    app = task.get("app_context", "目标应用").split("/")[0].strip()
    intent = task.get("user_intent", "")

    def status_at(idx: int) -> str:
        if not steps_raw:
            return "pending"
        if idx < len(steps_raw) - 1:
            return "done" if steps_raw[idx].get("status") == "ok" else "fail"
        last = steps_raw[-1].get("status", "ok")
        if idx == len(steps_raw) - 1:
            return "done" if last == "ok" and success else "fail"
        return "done"

    pipeline = [
        ("Step 1 · 理解用户意图", f"解析指令：「{intent[:48]}{'…' if len(intent) > 48 else ''}」", 0),
        ("Step 2 · 选择目标 App", f"打开并聚焦：{app}", 1),
        ("Step 3 · 规划操作路径", "拆解子目标，排列页面跳转与表单填写顺序", 2),
        ("Step 4 · 执行关键操作", "完成搜索/选择/提交等核心 UI 操作", min(3, len(steps_raw) - 1) if steps_raw else 3),
        ("Step 5 · 返回结果并确认", f"校验：{task.get('success_criteria', '任务成功标准')[:40]}…", len(steps_raw) - 1 if steps_raw else 4),
    ]

    for title, body, idx in pipeline:
        st_status = status_at(idx)
        icon = {"done": "✅", "fail": "❌", "pending": "⏳"}[st_status]
        st.markdown(
            f"""
            <div class="step-card {st_status}">
                <p class="step-title">{icon} {title}</p>
                <p class="step-body">{body}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_sidebar_info() -> None:
    from utils.config import HAS_OPENAI_API_KEY, USE_MOCK_LLM
    from utils.data_loader import records_file_mtime

    with st.sidebar:
        st.markdown("### 📱 Evaluation Lab")
        st.caption("手机 UIAgent 评测平台 Demo")
        st.divider()
        st.markdown("**运行模式**")
        mode = "Mock 模拟" if USE_MOCK_LLM else "API 增强可选"
        api_status = "已检测到 OPENAI_API_KEY" if HAS_OPENAI_API_KEY else "未配置 API Key"
        st.info(f"{mode}\n\n{api_status}。默认可复现模拟轨迹，无需真实设备或外部 API。")
        st.caption(f"数据更新：{records_file_mtime()}")
        st.divider()
        st.markdown("**导航**")
        try:
            st.page_link("app.py", label="首页 Dashboard", icon="🏠")
        except (KeyError, RuntimeError, ValueError):
            st.caption("首页 Dashboard")
