"""项目路径与全局配置。"""
from pathlib import Path
import os


def read_deployment_setting(name: str, default: str = "") -> str:
    """Read deployment settings from env first, then Streamlit secrets if present."""
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st

        secret_value = st.secrets.get(name, default)
        return str(secret_value) if secret_value else default
    except Exception:
        return default


ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

TASKS_FILE = DATA_DIR / "tasks.json"
AGENTS_FILE = DATA_DIR / "agents.json"
RECORDS_FILE = DATA_DIR / "evaluation_records.csv"
METRICS_FILE = DATA_DIR / "metrics_framework.json"
COMPETITORS_FILE = DATA_DIR / "competitors.json"
ERROR_TAXONOMY_FILE = DATA_DIR / "error_taxonomy.json"

PRIMARY_COLOR = "#FF6900"
SECONDARY_COLOR = "#1A1A2E"

USE_MOCK_LLM = os.getenv("USE_MOCK_LLM", "true").lower() in ("true", "1", "yes")
OPENAI_API_KEY = read_deployment_setting("OPENAI_API_KEY", "")
HAS_OPENAI_API_KEY = bool(OPENAI_API_KEY.strip())
OPENAI_BASE_URL = read_deployment_setting("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = read_deployment_setting("OPENAI_MODEL", "gpt-4o-mini")

# 手机智能操控任务分类（JD 对齐）
TASK_CATEGORIES = [
    "单 App 信息查询",
    "单 App 操作执行",
    "跨 App 多步骤任务",
    "系统设置类任务",
    "生活服务类任务",
    "内容生成与发送类任务",
    "异常处理类任务",
]

# 遗留场景标签（Case 详情展示）
TASK_TYPES = [
    "信息查询",
    "App 内搜索",
    "生活服务",
    "日程创建",
    "内容发送",
    "路线规划",
    "设置调整",
]

TASK_TYPE_TO_CATEGORY = {
    "信息查询": "单 App 信息查询",
    "App 内搜索": "单 App 操作执行",
    "生活服务": "生活服务类任务",
    "日程创建": "单 App 操作执行",
    "内容发送": "内容生成与发送类任务",
    "路线规划": "跨 App 多步骤任务",
    "设置调整": "系统设置类任务",
}

DIFFICULTIES = ["简单", "中等", "困难"]

# 错误类型（存储用英文 ID）
ERROR_NONE = "None"
ERROR_TYPES = [
    "Intent Misunderstanding",
    "Wrong App Selection",
    "UI Element Misclick",
    "Missing Permission",
    "Context Loss",
    "Multi-step Planning Failure",
    "Confirmation Missing",
    "No Result Returned",
]

ERROR_LABELS = {
    ERROR_NONE: "无错误",
    "Intent Misunderstanding": "意图理解错误",
    "Wrong App Selection": "应用选择错误",
    "UI Element Misclick": "UI 元素误点",
    "Missing Permission": "权限缺失",
    "Context Loss": "上下文丢失",
    "Multi-step Planning Failure": "多步规划失败",
    "Confirmation Missing": "确认环节缺失",
    "No Result Returned": "无结果返回",
}

def error_display(error_id: str) -> str:
    if not error_id or error_id in (ERROR_NONE, "无"):
        return ERROR_LABELS[ERROR_NONE]
    return f"{error_id}（{ERROR_LABELS.get(error_id, error_id)}）"
