"""模拟手机 UIAgent 任务执行轨迹（确定性种子，可复现）。"""
import hashlib
import random
from typing import Any

from utils.config import ERROR_NONE, ERROR_TYPES


def _seed(task_id: str, agent_id: str, extra: str = "") -> int:
    raw = f"{task_id}:{agent_id}:{extra}"
    return int(hashlib.md5(raw.encode()).hexdigest()[:8], 16)


def _difficulty_factor(difficulty: str) -> float:
    return {"简单": 0.0, "中等": 0.12, "困难": 0.28}.get(difficulty, 0.1)


def _category_penalty(task_category: str, agent: dict) -> float:
    """按 Agent 弱项与任务分类叠加失败概率。"""
    weaknesses = agent.get("weaknesses", [])
    penalty = 0.0
    mapping = {
        "跨 App 多步骤任务": "跨 App 导航",
        "系统设置类任务": "系统深层设置",
        "内容生成与发送类任务": "权限与确认",
        "单 App 操作执行": "复杂列表滚动",
        "生活服务类任务": "第三方小程序",
        "异常处理类任务": "异常恢复",
    }
    hint = mapping.get(task_category, "")
    for w in weaknesses:
        if hint and hint in w:
            penalty += 0.08
    if task_category == "跨 App 多步骤任务":
        penalty += 0.06
    if task_category == "异常处理类任务":
        penalty += 0.05
    return min(penalty, 0.28)


def _pick_error_type(rng: random.Random, agent: dict, task: dict, success: bool) -> str:
    if success:
        return ERROR_NONE
    weights = agent.get("error_weights", {})
    pool = list(ERROR_TYPES)
    default = {e: 1.0 for e in pool}
    merged = {**default, **weights}
    cat = task.get("task_category", "")
    if task.get("difficulty") == "困难":
        merged["UI Element Misclick"] = merged.get("UI Element Misclick", 1) * 1.4
        merged["Context Loss"] = merged.get("Context Loss", 1) * 1.3
    if cat in ("系统设置类任务", "内容生成与发送类任务"):
        merged["Confirmation Missing"] = merged.get("Confirmation Missing", 1) * 1.5
        merged["Missing Permission"] = merged.get("Missing Permission", 1) * 1.3
    if cat == "跨 App 多步骤任务":
        merged["Wrong App Selection"] = merged.get("Wrong App Selection", 1) * 1.4
        merged["Multi-step Planning Failure"] = merged.get("Multi-step Planning Failure", 1) * 1.3
    if cat == "异常处理类任务":
        merged["Missing Permission"] = merged.get("Missing Permission", 1) * 1.5
        merged["No Result Returned"] = merged.get("No Result Returned", 1) * 1.2
    total = sum(merged.get(e, 1) for e in pool)
    roll = rng.random() * total
    acc = 0.0
    for e in pool:
        acc += merged.get(e, 1)
        if roll <= acc:
            return e
    return pool[-1]


def _failure_reason(error_type: str, task: dict) -> str:
    reasons = {
        "Intent Misunderstanding": f"未能准确理解「{task.get('user_intent', '')[:24]}…」中的关键约束",
        "Wrong App Selection": "打开了错误的 App 或入口，后续步骤全部偏离目标",
        "UI Element Misclick": "未能定位到目标控件，可能因动态布局或弹窗遮挡",
        "Missing Permission": "未处理系统权限弹窗，任务在授权环节中断",
        "Context Loss": "多步任务中途丢失上下文，未完成全部子目标",
        "Multi-step Planning Failure": "步骤顺序不合理或遗漏必要中间页面",
        "Confirmation Missing": "敏感操作未触发二次确认即执行",
        "No Result Returned": "流程结束但未产生可验证的结果或用户反馈",
        ERROR_NONE: "",
    }
    return reasons.get(error_type, "未知错误导致任务失败")


def _build_steps(
    rng: random.Random,
    task: dict,
    agent: dict,
    success: bool,
    step_count: int,
) -> list[dict]:
    app = task.get("app_context", "当前应用")
    intent = task.get("user_intent", "")
    templates = [
        ("解析用户意图", "语音/文本输入", "ok"),
        ("打开目标应用", app.split("/")[0].strip(), "ok"),
        ("导航至功能入口", "首页 Tab / 搜索框", "ok"),
        ("输入或选择参数", "表单 / 列表项", "ok"),
        ("确认并提交", "主操作按钮", "ok"),
        ("校验结果页", "结果展示区", "ok"),
    ]
    steps = []
    for i in range(step_count):
        if i < len(templates):
            action, target, status = templates[i]
        else:
            action = f"继续子步骤 {i - len(templates) + 1}"
            target = "子页面控件"
            status = "ok"
        if not success and i == step_count - 1:
            status = "fail"
            action = "执行失败"
            target = "目标 UI 元素"
        steps.append(
            {
                "step_no": i + 1,
                "action": action,
                "ui_target": target,
                "status": status,
                "detail": intent if i == 0 else "",
            }
        )
    return steps


def run_simulation(task: dict, agent: dict, seed_extra: str = "") -> dict[str, Any]:
    """对指定任务与 Agent 生成模拟评测结果（可复现）。"""
    rng = random.Random(_seed(task["task_id"], agent["agent_id"], seed_extra))
    base_rate = agent.get("base_success_rate", 0.5)
    noise = agent.get("avg_step_noise", 0)
    diff_f = _difficulty_factor(task.get("difficulty", "中等"))
    cat_pen = _category_penalty(task.get("task_category", ""), agent)
    success_prob = max(0.05, min(0.95, base_rate - diff_f - cat_pen + rng.uniform(-0.08, 0.08)))
    success = rng.random() < success_prob

    expected = task.get("expected_steps", 5)
    step_count = max(2, int(expected + rng.randint(-1, 2) + noise))
    if not success:
        step_count = max(2, step_count - rng.randint(0, 2))

    duration_sec = round(
        step_count * rng.uniform(2.5, 5.5) * (1.2 if task.get("difficulty") == "困难" else 1.0),
        1,
    )
    error_type = _pick_error_type(rng, agent, task, success)
    failure_reason = "" if success else _failure_reason(error_type, task)
    steps = _build_steps(rng, task, agent, success, step_count)

    return {
        "success": success,
        "step_count": step_count,
        "duration_sec": duration_sec,
        "error_type": error_type,
        "failure_reason": failure_reason,
        "steps": steps,
        "success_prob": round(success_prob, 3),
    }
