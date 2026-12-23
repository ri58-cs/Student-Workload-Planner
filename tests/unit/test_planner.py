from datetime import date, timedelta
from app.services.planner import calculate_priority, get_workload_summary


def test_high_priority():
    due = (date.today() + timedelta(days=1)).isoformat()
    assert calculate_priority(due, 2) == "High"


def test_medium_priority():
    due = (date.today() + timedelta(days=5)).isoformat()
    assert calculate_priority(due, 2) == "Medium"


def test_low_priority():
    due = (date.today() + timedelta(days=15)).isoformat()
    assert calculate_priority(due, 2) == "Low"


def test_workload_summary():
    tasks = [
        {"status": "Pending", "estimated_hours": 3},
        {"status": "Completed", "estimated_hours": 2},
        {"status": "In Progress", "estimated_hours": 4}
    ]

    result = get_workload_summary(tasks)

    assert result["total_tasks"] == 3
    assert result["pending_tasks"] == 2
    assert result["completed_tasks"] == 1
    assert result["total_pending_hours"] == 7
