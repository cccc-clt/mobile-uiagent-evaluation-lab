import unittest

import pandas as pd

from utils.config import ERROR_NONE
from utils.data_loader import load_agents, load_evaluation_records, load_tasks, normalize_evaluation_records


class NormalizeEvaluationRecordsTest(unittest.TestCase):
    def test_coerces_string_success_values_and_fills_empty_error_fields(self):
        df = pd.DataFrame(
            [
                {
                    "record_id": "R1",
                    "success": "False",
                    "error_type": "",
                    "failure_reason": None,
                    "simulated_at": "2026-05-30 10:00:00",
                },
                {
                    "record_id": "R2",
                    "success": "true",
                    "error_type": None,
                    "failure_reason": None,
                    "simulated_at": "bad-date",
                },
            ]
        )

        result = normalize_evaluation_records(df)

        self.assertFalse(bool(result.loc[0, "success"]))
        self.assertTrue(bool(result.loc[1, "success"]))
        self.assertEqual(result.loc[0, "error_type"], ERROR_NONE)
        self.assertEqual(result.loc[1, "error_type"], ERROR_NONE)
        self.assertEqual(result.loc[0, "failure_reason"], "")
        self.assertTrue(pd.isna(result.loc[1, "simulated_at"]))

    def test_adds_missing_required_columns_to_empty_frame(self):
        result = normalize_evaluation_records(pd.DataFrame())

        self.assertIn("success", result.columns)
        self.assertIn("simulated_at", result.columns)
        self.assertIn("error_type", result.columns)
        self.assertEqual(len(result), 0)


def test_load_tasks_returns_task_list():
    tasks = load_tasks()

    assert isinstance(tasks, list)
    assert tasks
    assert {"task_id", "task_name", "user_intent"}.issubset(tasks[0])


def test_load_agents_returns_agent_list():
    agents = load_agents()

    assert isinstance(agents, list)
    assert agents
    assert {"agent_id", "agent_name", "agent_type", "strengths", "weaknesses"}.issubset(agents[0])


def test_evaluation_records_contains_required_columns():
    records = load_evaluation_records()
    required = {
        "task_id",
        "agent_id",
        "success",
        "completion_time",
        "step_count",
        "error_type",
    }

    assert required.issubset(records.columns)
    assert not records.empty


if __name__ == "__main__":
    unittest.main()
