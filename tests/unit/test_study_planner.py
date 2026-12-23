from datetime import date, timedelta
import pytest
from app.services.study_planner import (
    generate_weekly_plan,
    get_daily_plan
)


def test_weekly_plan():
    tasks = [
        {
            "title": "Database Assignment",
            "due_date": (date.today() + timedelta(days=1)).isoformat(),
            "estimated_hours": 3,
            "priority": "High",
            "status": "Pending"
        }
    ]

    result = generate_weekly_plan(tasks, 4)

    assert len(result["days"]) == 7
    assert result["total_pending_tasks"] == 1
    assert result["total_planned_hours"] == 3


def test_completed_task_excluded():
    tasks = [
        {
            "title": "Finished Assignment",
            "due_date": date.today().isoformat(),
            "estimated_hours": 2,
            "priority": "High",
            "status": "Completed"
        }
    ]

    result = generate_weekly_plan(tasks, 4)

    assert result["total_pending_tasks"] == 0
    assert result["total_planned_hours"] == 0


def test_daily_capacity_validation():
    with pytest.raises(ValueError):
        generate_weekly_plan([], 0)


def test_daily_plan_selection():
    result = generate_weekly_plan([], 4)
    selected = get_daily_plan(result, date.today())

    assert selected is not None
    assert selected["total_hours"] == 0
