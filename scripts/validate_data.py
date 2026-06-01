"""Validate project JSON and CSV data files."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

TASK_REQUIRED_FIELDS = {
    "task_id",
    "task_name",
    "user_intent",
    "task_type",
    "difficulty",
    "expected_steps",
    "success_criteria",
}
AGENT_REQUIRED_FIELDS = {
    "agent_id",
    "agent_name",
    "agent_type",
    "strengths",
    "weaknesses",
}
RECORD_REQUIRED_COLUMNS = {
    "task_id",
    "agent_id",
    "success",
    "completion_time",
    "step_count",
    "error_type",
}


def _load_json(path: Path) -> tuple[object | None, list[str]]:
    try:
        return json.loads(path.read_text(encoding="utf-8")), []
    except FileNotFoundError:
        return None, [f"缺少文件：{path}"]
    except json.JSONDecodeError as exc:
        return None, [f"JSON 格式错误：{path.name}（{exc}）"]


def _missing_fields(item: dict, required: set[str]) -> list[str]:
    return sorted(field for field in required if field not in item)


def validate_tasks() -> list[str]:
    data, errors = _load_json(DATA_DIR / "tasks.json")
    if errors:
        return errors
    if not isinstance(data, list):
        return ["tasks.json 必须是数组"]

    result: list[str] = []
    for idx, task in enumerate(data, start=1):
        if not isinstance(task, dict):
            result.append(f"tasks.json 第 {idx} 条不是对象")
            continue
        missing = _missing_fields(task, TASK_REQUIRED_FIELDS)
        if missing:
            result.append(f"tasks.json 第 {idx} 条缺少字段：{', '.join(missing)}")
    return result


def validate_agents() -> list[str]:
    data, errors = _load_json(DATA_DIR / "agents.json")
    if errors:
        return errors
    if not isinstance(data, list):
        return ["agents.json 必须是数组"]

    result: list[str] = []
    for idx, agent in enumerate(data, start=1):
        if not isinstance(agent, dict):
            result.append(f"agents.json 第 {idx} 条不是对象")
            continue
        missing = _missing_fields(agent, AGENT_REQUIRED_FIELDS)
        if missing:
            result.append(f"agents.json 第 {idx} 条缺少字段：{', '.join(missing)}")
    return result


def validate_records() -> list[str]:
    path = DATA_DIR / "evaluation_records.csv"
    try:
        records = pd.read_csv(path, encoding="utf-8")
    except FileNotFoundError:
        return [f"缺少文件：{path}"]
    except pd.errors.EmptyDataError:
        return ["evaluation_records.csv 为空"]
    except pd.errors.ParserError as exc:
        return [f"CSV 格式错误：evaluation_records.csv（{exc}）"]

    missing = sorted(RECORD_REQUIRED_COLUMNS - set(records.columns))
    return [f"evaluation_records.csv 缺少字段：{', '.join(missing)}"] if missing else []


def validate_all() -> list[str]:
    errors: list[str] = []
    errors.extend(validate_tasks())
    errors.extend(validate_agents())
    errors.extend(validate_records())
    return errors


def main() -> int:
    errors = validate_all()
    if errors:
        print("数据校验失败：")
        for error in errors:
            print(f"- {error}")
        return 1

    print("数据校验通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
