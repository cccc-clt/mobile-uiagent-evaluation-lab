"""Agent 评测模拟页面。"""
import plotly.graph_objects as go
import streamlit as st

from utils.config import HAS_OPENAI_API_KEY, error_display
from utils.data_loader import (
    append_evaluation_record,
    get_agent_by_id,
    get_task_by_id,
    load_agents,
    load_tasks,
)
from utils.evaluator import full_evaluation
from utils.ui_theme import (
    inject_custom_css,
    render_execution_pipeline,
    render_kpi_cards,
    render_page_header,
    render_section,
    render_sidebar_info,
)

st.set_page_config(page_title="Agent 评测模拟", page_icon="🤖", layout="wide")
inject_custom_css()
render_sidebar_info()
render_page_header(
    "Agent 评测模拟",
    "",
    intro=(
        "任务验收不是「成功 / 失败」的二值判断 — 需要知道：在哪一步失败、"
        "失败属于哪类错误（意图理解层还是 UI 操作层）、以及对应哪个产品优化方向。"
        "本页复现完整的单次评测链路：从意图解析到结果验收，输出 8 项指标快照与结构化优化建议，"
        "模拟产品经理在效果评审会上的演示流程。"
    ),
)

tasks = load_tasks()
agents = load_agents()
if not tasks:
    st.warning("暂无任务 Case 数据，请检查 data/tasks.json。")
    st.stop()
if not agents:
    st.warning("暂无 Agent 数据，请检查 data/agents.json。")
    st.stop()

task_options = {f"{t['task_id']} · {t['task_name']}": t["task_id"] for t in tasks}
agent_options = {a["display_name"]: a["agent_id"] for a in agents}

st.markdown("##### 选择评测对象")
c1, c2 = st.columns(2)
with c1:
    task_label = st.selectbox("任务 Case", list(task_options.keys()))
with c2:
    agent_label = st.selectbox("Agent", list(agent_options.keys()))

real_llm_mode = st.checkbox(
    "真实 LLM 分析模式（预留入口）",
    value=False,
    disabled=not HAS_OPENAI_API_KEY,
    help="默认关闭，不会自动调用外部 API。检测到 OPENAI_API_KEY 后可作为后续真实分析模式入口。",
)
if real_llm_mode:
    st.info("已启用预留入口。本 Demo 仍先使用可复现模拟结果，避免部署环境自动产生外部 API 调用。")

task = get_task_by_id(task_options[task_label])
agent = get_agent_by_id(agent_options[agent_label])

if task and agent:
    with st.expander("查看 Case 定义", expanded=False):
        st.markdown(f"**分类**：{task.get('task_category', '—')}  ·  **难度**：{task['difficulty']}")
        st.markdown(f"**用户意图**：{task['user_intent']}")
        st.markdown(f"**成功标准**：{task['success_criteria']}")

run = st.button("开始模拟评测", type="primary", width="stretch")

if run and task and agent:
    st.session_state["last_simulation"] = {
        "task": task,
        "agent": agent,
        "result": full_evaluation(task, agent),
    }

if "last_simulation" in st.session_state:
    sim = st.session_state["last_simulation"]
    task, agent, result = sim["task"], sim["agent"], sim["result"]

    if result["success"]:
        st.success("评测完成：任务已成功达成")
    else:
        st.warning("评测完成：任务未通过成功标准")

    render_kpi_cards([
        {"label": "是否完成", "value": "是" if result["success"] else "否"},
        {"label": "步骤数", "value": str(result["step_count"])},
        {"label": "完成时长", "value": f"{result['duration_sec']}s"},
        {"label": "意图理解率", "value": f"{result['intent_understanding_rate']:.0f}%", "hint": "Intent Understanding Rate"},
    ])

    left, right = st.columns([1.1, 1])

    with left:
        render_section("任务执行过程", "五步执行链路 — 定位失败发生在哪一层，是产品改进的起点")
        render_execution_pipeline(task, result)
        with st.expander("查看底层操作轨迹"):
            for step in result["steps"]:
                icon = "✅" if step["status"] == "ok" else "❌"
                st.markdown(f"{icon} 步骤 {step['step_no']} · {step['action']} → `{step['ui_target']}`")

    with right:
        render_section("评测结果")
        st.markdown(f"**错误类型**：{error_display(result['error_type'])}")
        if result["failure_reason"]:
            st.markdown(f"**失败原因**：{result['failure_reason']}")

        render_section("产品优化建议", "基于错误类型的定向改进方向 — 可直接写入 PRD 或复盘文档")
        for tip in result.get("suggestions", []):
            st.markdown(f"- {tip}")

        render_section("产品指标雷达", "本次评测八项指标快照")
        categories = [
            "Intent Understanding Rate",
            "Task Completion Rate",
            "Step Accuracy",
            "Error Recovery Rate",
            "Cross-App Success Rate",
            "Safety Risk Rate",
        ]
        values = [
            result["intent_understanding_rate"],
            result["task_completion_rate"],
            result["step_accuracy"],
            result["error_recovery_rate"],
            result["cross_app_success_rate"],
            max(0, 100 - result["safety_risk_rate"]),
        ]
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=values + [values[0]],
            theta=categories + [categories[0]],
            fill="toself",
            line_color="#FF6900",
        ))
        fig.update_layout(
            polar=dict(radialaxis=dict(range=[0, 100])),
            height=360,
            margin=dict(l=30, r=30, t=20, b=20),
            showlegend=False,
        )
        st.plotly_chart(fig, width="stretch")

    if st.button("保存到评测记录", width="stretch"):
        from datetime import datetime

        record = {
            "record_id": f"R-live-{datetime.now().strftime('%H%M%S')}",
            "task_id": task["task_id"],
            "agent_id": agent["agent_id"],
            "task_category": task.get("task_category", ""),
            "task_type": task.get("task_type", ""),
            "difficulty": task["difficulty"],
            "success": result["success"],
            "step_count": result["step_count"],
            "duration_sec": result["duration_sec"],
            "error_type": result["error_type"],
            "failure_reason": result["failure_reason"],
            "simulated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "intent_understanding_rate": result["intent_understanding_rate"],
            "task_completion_rate": result["task_completion_rate"],
            "step_accuracy": result["step_accuracy"],
            "average_completion_time": result["average_completion_time"],
            "user_confirmation_count": result["user_confirmation_count"],
            "error_recovery_rate": result["error_recovery_rate"],
            "cross_app_success_rate": result["cross_app_success_rate"],
            "safety_risk_rate": result["safety_risk_rate"],
        }
        if append_evaluation_record(record):
            st.success("已写入评测记录，可在「Case 分析报告」查看。")
        else:
            st.session_state.setdefault("session_records", []).append(record)
            st.warning("云端环境无法持久化写入，已保留在本次会话。")
