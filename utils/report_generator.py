"""基于评测记录生成产品分析总结与结构化优化建议。"""
import pandas as pd

from utils.config import ERROR_LABELS, ERROR_NONE, error_display


def _rule_based_summary(df: pd.DataFrame, agent_label: str = "所选 Agent") -> str:
    if df.empty:
        return "当前筛选条件下无评测记录，请放宽筛选或先运行模拟评测。"

    total = len(df)
    success_rate = df["success"].mean() * 100
    avg_steps = df["step_count"].mean()
    time_col = "completion_time" if "completion_time" in df.columns else "duration_sec"
    avg_duration = df[time_col].mean() if time_col in df.columns else 0

    col = "task_category" if "task_category" in df.columns else "task_type"
    by_type = df.groupby(col)["success"].mean().sort_values(ascending=False)
    best_type = by_type.index[0] if len(by_type) else "—"
    worst_type = by_type.index[-1] if len(by_type) else "—"
    best_rate = by_type.iloc[0] * 100 if len(by_type) else 0
    worst_rate = by_type.iloc[-1] * 100 if len(by_type) else 0

    failed = df[df["success"] == False]  # noqa: E712
    if len(failed) > 0:
        top_error = failed["error_type"].value_counts().index[0]
        error_pct = failed["error_type"].value_counts().iloc[0] / len(failed) * 100
        top_error_show = error_display(top_error)
    else:
        top_error_show = "无显著错误"
        error_pct = 0

    agents = df["agent_id"].unique()
    agent_part = f"覆盖 {len(agents)} 个 Agent、" if len(agents) > 1 else f"{agent_label} "

    summary = (
        f"基于 {total} 条模拟评测记录，{agent_part}"
        f"整体 Task Completion Rate 约 {success_rate:.1f}%，"
        f"平均消耗 {avg_steps:.1f} 步、{avg_duration:.1f} 秒（Average Completion Time）。"
        f"在「{best_type}」类任务中表现最好（成功率约 {best_rate:.0f}%），"
        f"而「{worst_type}」类任务成功率仅约 {worst_rate:.0f}%，是主要短板。"
    )
    if len(failed) > 0:
        summary += (
            f"失败样本中约 {error_pct:.0f}% 集中在 {top_error_show}，"
            f"建议结合 Error Recovery Rate 与 Step Accuracy 做针对性迭代。"
        )
    else:
        summary += "当前筛选范围内未发现失败记录，整体稳定性较好，可扩大困难 Case 覆盖。"

    if worst_rate < 50 and worst_type in ("跨 App 多步骤任务", "系统设置类任务", "内容生成与发送类任务"):
        summary += (
            " 建议优先优化跨 App 链路与安全确认机制，并跟踪 Cross-App Task Success Rate 与 Safety Risk Rate。"
        )
    elif success_rate >= 75:
        summary += " 可将高成功率 Case 固化为回归评测集，用于版本效果验收与效果跟踪。"
    else:
        summary += " 建议结合竞品在移动端适配与工具调用上的优势，分阶段提升多步稳定性。"
    return summary


def generate_product_recommendations(df: pd.DataFrame) -> dict[str, list[str]]:
    """结构化产品优化建议：问题 / 原因 / 方案 / 指标验证。"""
    if df.empty:
        return {
            "problems": ["当前无足够评测样本支撑分析"],
            "causes": ["请放宽筛选或补充模拟评测"],
            "improvements": ["先完成核心场景 Case 覆盖再生成建议"],
            "metric_validation": ["Task Completion Rate — 建立基线后复测"],
        }

    col = "task_category" if "task_category" in df.columns else "task_type"
    success_rate = df["success"].mean()
    failed = df[df["success"] == False]  # noqa: E712

    problems: list[str] = []
    causes: list[str] = []
    improvements: list[str] = []
    validations: list[str] = []

    by_cat = df.groupby(col)["success"].mean()
    if len(by_cat) > 0:
        worst_cat = by_cat.idxmin()
        worst_rate = by_cat.min()
        if worst_rate < 0.6:
            problems.append(f"「{worst_cat}」类任务成功率偏低（约 {worst_rate*100:.0f}%），拖累整体效果验收。")

    if success_rate < 0.65:
        problems.append(f"整体 Task Completion Rate 仅 {success_rate*100:.1f}%，未达产品可用性预期。")

    if len(failed) > 0:
        top_errors = failed["error_type"].value_counts().head(2)
        for err, cnt in top_errors.items():
            if err and err != ERROR_NONE:
                pct = cnt / len(failed) * 100
                zh = ERROR_LABELS.get(err, err)
                problems.append(f"{err}（{zh}）占失败样本约 {pct:.0f}%。")

    if "step_count" in df.columns and "expected_steps" not in df.columns:
        high_step = df[df["step_count"] > df["step_count"].median() + 2]
        if len(high_step) > len(df) * 0.2:
            problems.append("部分任务步骤数偏高，影响 Average Completion Time 与体验。")

    if len(failed) > 0:
        if (failed["error_type"] == "Context Loss").any():
            causes.append("跨 App 跳转时上下文未持久化，子目标状态丢失。")
        if (failed["error_type"] == "UI Element Misclick").any():
            causes.append("动态布局/WebView 导致控件定位不稳定。")
        if (failed["error_type"] == "Confirmation Missing").any():
            causes.append("敏感操作链路未强制插入用户确认节点。")
        if (failed["error_type"] == "Missing Permission").any():
            causes.append("权限弹窗处理策略缺失，异常恢复流程未覆盖。")
        if (failed["error_type"] == "Intent Misunderstanding").any():
            causes.append("意图槽位抽取不完整，缺少澄清交互。")

    if not causes:
        causes.append("当前失败样本分散，需按 task_category 聚类深挖共性根因。")

    if (failed["error_type"] == "Context Loss").any() if len(failed) else False:
        improvements.append("为跨 App 任务增加子目标检查点与链路可观测日志。")
    if (failed["error_type"] == "Confirmation Missing").any() if len(failed) else False:
        improvements.append("定义敏感操作白名单，默认二次确认并可配置免确认。")
    if (failed["error_type"] == "UI Element Misclick").any() if len(failed) else False:
        improvements.append("引入控件语义标签 + 截图对比的双通道 UI 定位。")
    if len(by_cat) > 0 and by_cat.min() < 0.6:
        improvements.append(f"针对「{by_cat.idxmin()}」类任务补充 10+ 困难 Case 并优先迭代。")
    improvements.append("建立周度效果跟踪看板，按 Agent × 任务分类下钻失败原因。")

    validations.extend([
        "Task Completion Rate — 对比优化前后同评测集成功率",
        "Step Accuracy — 对齐专家轨迹，统计有效步骤占比",
        "Cross-App Task Success Rate — 单独验收跨 App 子集",
        "Safety Risk Rate — 敏感操作未确认事件应下降",
        "Error Recovery Rate — 异常类 Case 专项回归",
        "Intent Understanding Rate — 抽样人工校验意图槽位",
    ])

    return {
        "problems": problems[:4] or ["未发现显著集中问题，建议扩大困难样本量"],
        "causes": causes[:4],
        "improvements": improvements[:4],
        "metric_validation": validations[:5],
    }


def generate_summary(
    df: pd.DataFrame,
    agent_label: str = "所选 Agent",
    use_llm: bool = False,
) -> str:
    from utils.config import HAS_OPENAI_API_KEY

    base = _rule_based_summary(df, agent_label)
    if use_llm and HAS_OPENAI_API_KEY:
        try:
            from utils.llm_client import summarize_report

            polished = summarize_report(base, df)
            if polished:
                return polished
        except Exception:
            pass
    return base
