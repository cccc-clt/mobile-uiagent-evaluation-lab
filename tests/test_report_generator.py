import pandas as pd

import utils.config as config
import utils.llm_client as llm_client
import utils.report_generator as report_generator
from utils.report_generator import generate_summary


def test_report_generator_creates_case_analysis_text():
    records = pd.DataFrame(
        [
            {
                "agent_id": "agent_a",
                "task_category": "跨 App 多步骤任务",
                "success": True,
                "step_count": 5,
                "completion_time": 18.0,
                "error_type": "None",
            },
            {
                "agent_id": "agent_a",
                "task_category": "系统设置类任务",
                "success": False,
                "step_count": 4,
                "completion_time": 16.0,
                "error_type": "Context Loss",
            },
        ]
    )

    text = generate_summary(records, agent_label="测试 Agent")

    assert isinstance(text, str)
    assert "Task Completion Rate" in text
    assert "模拟评测记录" in text


def test_report_generator_calls_llm_only_when_user_enables_it(monkeypatch):
    records = pd.DataFrame(
        [
            {
                "agent_id": "agent_a",
                "task_category": "单 App 信息查询",
                "success": True,
                "step_count": 3,
                "completion_time": 8.0,
                "error_type": "None",
            }
        ]
    )
    calls = []

    def fake_summarize_report(base_summary, df):
        calls.append((base_summary, len(df)))
        return "LLM 润色结果"

    monkeypatch.setattr(config, "OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(config, "HAS_OPENAI_API_KEY", True)
    monkeypatch.setattr(report_generator, "HAS_OPENAI_API_KEY", True, raising=False)
    monkeypatch.setattr(llm_client, "summarize_report", fake_summarize_report)

    rule_based = generate_summary(records, use_llm=False)
    llm_based = generate_summary(records, use_llm=True)

    assert rule_based != "LLM 润色结果"
    assert llm_based == "LLM 润色结果"
    assert calls == [(rule_based, 1)]
