from datetime import date, timedelta

from app.database.db import init_db, get_connection
from app.auth.security import hash_password
from app.repositories.course_repository import add_course
from app.repositories.task_repository import add_task
from app.services.planner import calculate_priority

init_db()

DEMO_PASSWORD = "Demo@12345"

demo_users = [
    ("Demo Student One", "student1@planner.com"),
    ("Demo Student Two", "student2@planner.com")
]

course_names = [
    ("Database Systems", "CS301"),
    ("Software Engineering", "CS302"),
    ("Data Structures", "CS303"),
    ("Operating Systems", "CS304"),
    ("Computer Networks", "CS305"),
    ("Web Development", "CS306"),
    ("Artificial Intelligence", "CS307")
]

task_templates = [
    ("Assignment 1", "Assignment", 3),
    ("Assignment 2", "Assignment", 4),
    ("Class Quiz", "Quiz", 1),
    ("Midterm Preparation", "Exam", 5),
    ("Research Work", "Project", 6),
    ("Lab Practice", "Assignment", 2),
    ("Final Exam Preparation", "Exam", 8),
    ("Chapter Revision", "Other", 2)
]

connection = get_connection()

try:
    for user_name, email in demo_users:
        existing = connection.execute(
            "SELECT id FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if existing:
            user_id = existing["id"]
            connection.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?",
                (hash_password(DEMO_PASSWORD), user_id)
            )
        else:
            cursor = connection.execute(
                """
                INSERT INTO users (name, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (user_name, email, hash_password(DEMO_PASSWORD))
            )
            user_id = cursor.lastrowid

        connection.commit()

        print(f"\nUser ready: {email}")

        for course_name, course_code in course_names:
            existing_course = connection.execute(
                """
                SELECT id FROM courses
                WHERE user_id = ? AND course_code = ?
                """,
                (user_id, course_code)
            ).fetchone()

            if existing_course:
                course_id = existing_course["id"]
            else:
                course_id = add_course(
                    user_id,
                    course_name,
                    course_code,
                    "Demo Instructor"
                )

            for index, (task_title, task_type, hours) in enumerate(task_templates):
                title = f"{course_code} - {task_title}"

                existing_task = connection.execute(
                    """
                    SELECT id FROM tasks
                    WHERE user_id = ? AND course_id = ? AND title = ?
                    """,
                    (user_id, course_id, title)
                ).fetchone()

                if existing_task:
                    continue

                due_date = (
                    date.today() + timedelta(days=index * 3 + 1)
                ).isoformat()

                priority = calculate_priority(due_date, hours)

                add_task(
                    user_id=user_id,
                    course_id=course_id,
                    title=title,
                    due_date=due_date,
                    description=f"Sample {task_type} for {course_name}",
                    task_type=task_type,
                    estimated_hours=hours,
                    priority=priority
                )

    connection.commit()

finally:
    connection.close()

# Verify final records
connection = get_connection()

print("\n========== DEMO DATA SUMMARY ==========")

for _, email in demo_users:
    user = connection.execute(
        "SELECT id, name FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    course_count = connection.execute(
        "SELECT COUNT(*) FROM courses WHERE user_id = ?",
        (user["id"],)
    ).fetchone()[0]

    task_count = connection.execute(
        "SELECT COUNT(*) FROM tasks WHERE user_id = ?",
        (user["id"],)
    ).fetchone()[0]

    print(f"\n{user['name']}")
    print(f"Email: {email}")
    print(f"Courses: {course_count}")
    print(f"Tasks: {task_count}")

connection.close()
print("\nSTEP 5 COMPLETED SUCCESSFULLY!")
