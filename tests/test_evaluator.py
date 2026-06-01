import pandas as pd

from utils.evaluator import summarize_evaluation_records


def test_evaluator_summarizes_records():
    records = pd.DataFrame(
        [
            {"success": True, "completion_time": 10.0, "error_type": "None"},
            {"success": False, "completion_time": 20.0, "error_type": "Context Loss"},
            {"success": False, "completion_time": 30.0, "error_type": "Context Loss"},
        ]
    )

    summary = summarize_evaluation_records(records)

    assert summary["total_records"] == 3
    assert summary["success_rate"] == 1 / 3
    assert summary["average_completion_time"] == 20.0
    assert summary["error_type_distribution"] == {"Context Loss": 2}
