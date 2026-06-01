from utils.data_loader import load_agents, load_tasks
from utils.simulator import run_simulation


def test_simulator_generates_execution_result_for_task():
    task = load_tasks()[0]
    agent = load_agents()[0]

    result = run_simulation(task, agent, seed_extra="pytest")

    assert isinstance(result["success"], bool)
    assert result["step_count"] >= 2
    assert result["duration_sec"] > 0
    assert isinstance(result["steps"], list)
    assert result["steps"]
    assert "error_type" in result
