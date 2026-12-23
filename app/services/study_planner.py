from datetime import date, timedelta


def generate_weekly_plan(tasks, daily_capacity=4):
    """
    Distribute pending task hours across the next seven days.
    Tasks are prioritized by nearest deadline, then priority.
    """
    if daily_capacity <= 0:
        raise ValueError("Daily capacity must be greater than zero.")

    today = date.today()
    week_end = today + timedelta(days=6)

    days = {
        (today + timedelta(days=i)).isoformat(): {
            "date": (today + timedelta(days=i)).isoformat(),
            "tasks": [],
            "total_hours": 0.0,
            "remaining_hours": float(daily_capacity)
        }
        for i in range(7)
    }

    pending = [
        task for task in tasks
        if task.get("status") != "Completed"
    ]

    priority_order = {"High": 0, "Medium": 1, "Low": 2}

    pending.sort(
        key=lambda task: (
            max(date.fromisoformat(task["due_date"]), today),
            priority_order.get(task.get("priority", "Medium"), 1)
        )
    )

    unscheduled = []

    for task in pending:
        remaining = float(task["estimated_hours"])
        deadline = date.fromisoformat(task["due_date"])

        # Overdue tasks are treated as due today.
        last_day = min(max(deadline, today), week_end)

        for day_offset in range((last_day - today).days + 1):
            current_date = (today + timedelta(days=day_offset)).isoformat()
            day = days[current_date]

            available = day["remaining_hours"]

            if available <= 0:
                continue

            allocated = min(remaining, available)
            allocated = round(allocated, 2)

            if allocated > 0:
                day["tasks"].append({
                    "title": task["title"],
                    "course_name": task.get("course_name", ""),
                    "priority": task.get("priority", "Medium"),
                    "due_date": task["due_date"],
                    "hours": allocated
                })

                day["total_hours"] = round(
                    day["total_hours"] + allocated, 2
                )
                day["remaining_hours"] = round(
                    day["remaining_hours"] - allocated, 2
                )
                remaining = round(remaining - allocated, 2)

            if remaining <= 0:
                break

        if remaining > 0:
            unscheduled.append({
                "title": task["title"],
                "course_name": task.get("course_name", ""),
                "remaining_hours": remaining,
                "due_date": task["due_date"],
                "priority": task.get("priority", "Medium")
            })

    return {
        "start_date": today.isoformat(),
        "end_date": week_end.isoformat(),
        "days": list(days.values()),
        "unscheduled": unscheduled,
        "total_pending_tasks": len(pending),
        "total_planned_hours": round(
            sum(day["total_hours"] for day in days.values()), 2
        )
    }


def get_daily_plan(weekly_plan, selected_date):
    """Return the schedule for one selected day."""
    selected = selected_date.isoformat()

    for day in weekly_plan["days"]:
        if day["date"] == selected:
            return day

    return None
