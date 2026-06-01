"""评测指标计算与产品优化建议。"""
import random
from typing import Any

import pandas as pd

from utils.config import ERROR_NONE
from utils.simulator import run_simulation


def compute_product_metrics(
    task: dict,
    agent: dict,
    sim_result: dict,
    rng: random.Random | None = None,
) -> dict[str, float]:
    """八项产品化指标（0–100 或业务单位）。"""
    success = sim_result["success"]
    error = sim_result.get("error_type", ERROR_NONE)
    cat = task.get("task_category", "")
    expected = task.get("expected_steps", 5)
    steps = sim_result["step_count"]
    base = agent.get("base_success_rate", 0.5)

    intent_ok = error != "Intent Misunderstanding"
    intent_rate = min(100, (base * 100 + (15 if intent_ok else -25) + (10 if success else 0)))

    task_completion = 100.0 if success else 0.0

    correct_steps = steps if success else max(1, steps - 1)
    step_accuracy = min(100, correct_steps / max(steps, 1) * 100 * (1.0 if success else 0.6))

    avg_time = sim_result["duration_sec"]

    sensitive_cats = {"内容生成与发送类任务", "生活服务类任务", "系统设置类任务"}
    confirm_base = 2 if cat in sensitive_cats else 0
    if success and cat in sensitive_cats:
        confirm_count = confirm_base + (1 if agent.get("agent_id") == "xiaomi_uiagent" else 0)
    elif not success and error == "Confirmation Missing":
        confirm_count = 0
    else:
        confirm_count = confirm_base

    had_exception = cat == "异常处理类任务" or error in (
        "Missing Permission", "No Result Returned"
    )
    if had_exception:
        recovery = 85.0 if success else 20.0
    else:
        recovery = 95.0 if success else 70.0

    if cat == "跨 App 多步骤任务":
        cross_rate = 100.0 if success else 0.0
    else:
        cross_rate = min(100, base * 100 + 10)

    if error == "Confirmation Missing":
        safety_risk = min(100, 40 + (1 - base) * 40)
    elif cat in sensitive_cats and not success:
        safety_risk = 25.0
    else:
        safety_risk = max(0, 8 - (10 if agent.get("agent_id") == "xiaomi_uiagent" else 0))

    return {
        "intent_understanding_rate": round(intent_rate, 1),
        "task_completion_rate": round(task_completion, 1),
        "step_accuracy": round(step_accuracy, 1),
        "average_completion_time": round(avg_time, 1),
        "user_confirmation_count": float(confirm_count),
        "error_recovery_rate": round(recovery, 1),
        "cross_app_success_rate": round(cross_rate, 1),
        "safety_risk_rate": round(safety_risk, 1),
    }


def suggest_optimizations(
    task: dict,
    agent: dict,
    sim_result: dict,
) -> list[str]:
    """返回产品向优化建议。"""
    tips: list[str] = []
    error = sim_result.get("error_type", ERROR_NONE)
    cat = task.get("task_category", "")

    error_tips = {
        "UI Element Misclick": "建议引入「页面结构快照 + 控件语义标签」双通道定位，降低动态布局误判。",
        "Intent Misunderstanding": "在规划前增加「意图澄清卡片」，对时间、地点、对象等槽位做显式确认。",
        "Context Loss": "为跨 App 任务设计「子目标检查点」，每步写入短期记忆，防止上下文丢失。",
        "Confirmation Missing": "对发送/支付/删除类操作强制二次确认，并支持用户自定义安全白名单。",
        "Missing Permission": "建立权限预检测与引导流程，在任务规划阶段预判所需权限。",
        "Multi-step Planning Failure": "引入专家轨迹模板库，对高频多步任务提供规划先验。",
        "Wrong App Selection": "强化 App 意图消歧，结合包名白名单与用户默认 App 偏好。",
        "No Result Returned": "增加结果页校验规则，无有效反馈时自动重试或向用户说明。",
    }

    if not sim_result["success"]:
        tips.append(error_tips.get(error, "针对失败步骤增加可解释日志，帮助用户理解 Agent 停在哪一步。"))
    else:
        if sim_result["step_count"] > task.get("expected_steps", 5) + 2:
            tips.append("任务虽完成但步骤偏多，可优化快捷路径或复用上次成功轨迹。")
        else:
            tips.append("本次表现良好，可将该 Case 沉淀为高置信度示范轨迹用于回归测试。")

    if cat in ("跨 App 多步骤任务", "系统设置类任务") and agent.get("agent_id") != "xiaomi_uiagent":
        tips.append("移动端深度场景建议与系统能力（日历、地图、设置）做官方 SDK 级打通。")

    if len(tips) < 2:
        tips.append("持续收集同类任务失败样本，按错误类型做月度优先级复盘。")
    return tips[:4]


def full_evaluation(task: dict, agent: dict, seed_extra: str = "") -> dict[str, Any]:
    """完整评测：模拟 + 八项产品指标 + 建议。"""
    sim = run_simulation(task, agent, seed_extra)
    metrics = compute_product_metrics(task, agent, sim)
    suggestions = suggest_optimizations(task, agent, sim)
    return {**sim, **metrics, "suggestions": suggestions}


def summarize_evaluation_records(records: pd.DataFrame) -> dict[str, Any]:
    """Aggregate evaluation records for tests, scripts, and lightweight reports."""
    if records.empty:
        return {
            "total_records": 0,
            "success_rate": 0.0,
            "average_completion_time": 0.0,
            "error_type_distribution": {},
        }

    time_col = "completion_time" if "completion_time" in records.columns else "duration_sec"
    error_series = records.get("error_type", pd.Series(dtype="object")).fillna(ERROR_NONE)
    error_series = error_series[(error_series != ERROR_NONE) & (error_series != "无")]

    return {
        "total_records": int(len(records)),
        "success_rate": float(records["success"].mean()) if "success" in records.columns else 0.0,
        "average_completion_time": (
            float(pd.to_numeric(records[time_col], errors="coerce").mean())
            if time_col in records.columns
            else 0.0
        ),
        "error_type_distribution": error_series.value_counts().to_dict(),
    }
