from datetime import date


def calculate_priority(due_date, estimated_hours):
    """
    Calculate priority using deadline and estimated workload.
    """
    deadline = date.fromisoformat(due_date)
    days_left = (deadline - date.today()).days

    if days_left <= 2 or estimated_hours >= 8:
        return "High"

    if days_left <= 7 or estimated_hours >= 4:
        return "Medium"

    return "Low"


def get_workload_summary(tasks):
    pending = [
        task for task in tasks
        if task["status"] != "Completed"
    ]

    total_hours = sum(
        float(task["estimated_hours"]) for task in pending
    )

    return {
        "total_tasks": len(tasks),
        "pending_tasks": len(pending),
        "completed_tasks": sum(
            1 for task in tasks if task["status"] == "Completed"
        ),
        "total_pending_hours": round(total_hours, 2)
    }
