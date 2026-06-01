"""数据加载与缓存。"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.config import (
    AGENTS_FILE,
    COMPETITORS_FILE,
    ERROR_NONE,
    ERROR_TAXONOMY_FILE,
    METRICS_FILE,
    RECORDS_FILE,
    TASKS_FILE,
)


RECORD_COLUMNS = [
    "record_id",
    "task_id",
    "agent_id",
    "task_category",
    "task_type",
    "difficulty",
    "success",
    "completion_time",
    "step_count",
    "duration_sec",
    "error_type",
    "failure_reason",
    "simulated_at",
    "intent_understanding_rate",
    "task_completion_rate",
    "step_accuracy",
    "average_completion_time",
    "user_confirmation_count",
    "error_recovery_rate",
    "cross_app_success_rate",
    "safety_risk_rate",
]


def _read_json(path: Path, default: list | dict) -> list | dict:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        st.error(f"数据文件不存在：{path}")
    except json.JSONDecodeError as exc:
        st.error(f"JSON 数据格式错误：{path.name}（{exc}）")
    except OSError as exc:
        st.error(f"读取数据文件失败：{path.name}（{exc}）")
    return default


def _coerce_success(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if pd.isna(value):
        return False
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"true", "1", "yes", "y", "是"}:
            return True
        if normalized in {"false", "0", "no", "n", "否", ""}:
            return False
    return bool(value)


def normalize_evaluation_records(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize CSV records so pages can render even with partial or stringy data."""
    normalized = df.copy()
    if "completion_time" not in normalized.columns and "duration_sec" in normalized.columns:
        normalized["completion_time"] = normalized["duration_sec"]
    if "duration_sec" not in normalized.columns and "completion_time" in normalized.columns:
        normalized["duration_sec"] = normalized["completion_time"]

    for col in RECORD_COLUMNS:
        if col not in normalized.columns:
            normalized[col] = pd.Series(dtype="object")

    normalized = normalized[RECORD_COLUMNS]
    normalized["success"] = normalized["success"].map(_coerce_success).astype(bool)
    normalized["simulated_at"] = pd.to_datetime(
        normalized["simulated_at"], errors="coerce"
    )

    numeric_cols = [
        "step_count",
        "completion_time",
        "duration_sec",
        "intent_understanding_rate",
        "task_completion_rate",
        "step_accuracy",
        "average_completion_time",
        "user_confirmation_count",
        "error_recovery_rate",
        "cross_app_success_rate",
        "safety_risk_rate",
    ]
    for col in numeric_cols:
        normalized[col] = pd.to_numeric(normalized[col], errors="coerce").fillna(0)

    string_cols = [
        "record_id",
        "task_id",
        "agent_id",
        "task_category",
        "task_type",
        "difficulty",
    ]
    for col in string_cols:
        normalized[col] = normalized[col].fillna("").astype(str)

    normalized["error_type"] = (
        normalized["error_type"].fillna("").replace("", ERROR_NONE)
    )
    normalized["failure_reason"] = normalized["failure_reason"].fillna("").astype(str)
    return normalized


@st.cache_data
def load_tasks() -> list[dict]:
    data = _read_json(TASKS_FILE, [])
    return data if isinstance(data, list) else []


@st.cache_data
def load_agents() -> list[dict]:
    data = _read_json(AGENTS_FILE, [])
    return data if isinstance(data, list) else []


@st.cache_data
def load_metrics_framework() -> list[dict]:
    data = _read_json(METRICS_FILE, [])
    return data if isinstance(data, list) else data.get("metrics", [])


@st.cache_data
def load_competitors() -> dict:
    data = _read_json(COMPETITORS_FILE, {})
    return data if isinstance(data, dict) else {}


@st.cache_data
def load_error_taxonomy() -> list[dict]:
    data = _read_json(ERROR_TAXONOMY_FILE, [])
    return data if isinstance(data, list) else []


@st.cache_data
def load_evaluation_records() -> pd.DataFrame:
    try:
        df = pd.read_csv(RECORDS_FILE, encoding="utf-8")
    except FileNotFoundError:
        st.error(f"评测记录文件不存在：{RECORDS_FILE}")
        return normalize_evaluation_records(pd.DataFrame())
    except pd.errors.EmptyDataError:
        st.warning("评测记录 CSV 为空，已使用空数据集启动。")
        return normalize_evaluation_records(pd.DataFrame())
    except (pd.errors.ParserError, OSError) as exc:
        st.error(f"读取评测记录失败：{exc}")
        return normalize_evaluation_records(pd.DataFrame())
    return normalize_evaluation_records(df)


def get_task_by_id(task_id: str) -> dict | None:
    for t in load_tasks():
        if t["task_id"] == task_id:
            return t
    return None


def get_agent_by_id(agent_id: str) -> dict | None:
    for a in load_agents():
        if a["agent_id"] == agent_id:
            return a
    return None


def append_evaluation_record(record: dict) -> bool:
    """追加一条评测记录到 CSV。"""
    try:
        df = load_evaluation_records()
        new_row = normalize_evaluation_records(pd.DataFrame([record]))
        pd.concat([df, new_row], ignore_index=True)[RECORD_COLUMNS].to_csv(
            RECORDS_FILE, index=False, encoding="utf-8"
        )
        load_evaluation_records.clear()
        return True
    except Exception as exc:
        st.warning(f"评测记录写入失败：{exc}")
        return False


def records_file_mtime() -> str:
    if RECORDS_FILE.exists():
        import datetime

        ts = RECORDS_FILE.stat().st_mtime
        return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")
    return "—"
