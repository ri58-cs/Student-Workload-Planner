from datetime import date, timedelta
from app.database.db import get_connection

TARGET_EMAIL = "test1@gmail.com"

COURSES = [
    ("Discrete Mathematics", "CS3201", "Academic Instructor"),
    ("Data Structures", "CS3202", "Academic Instructor"),
    ("Database Systems", "CS3203", "Academic Instructor"),
    ("Software Engineering", "CS3204", "Academic Instructor"),
    ("Computer Organization", "CS3205", "Academic Instructor"),
    ("Operating Systems", "CS3206", "Academic Instructor"),
    ("Computer Networks", "CS3207", "Academic Instructor"),
    ("Web Engineering", "CS3208", "Academic Instructor"),
    ("Artificial Intelligence", "CS3209", "Academic Instructor"),
    ("Cyber Security", "CS3210", "Academic Instructor"),
]

TASKS = [
    ("Discrete Mathematics Assignment", "Assignment", 2, 2.0, "High"),
    ("Data Structures Practice", "Assignment", 4, 2.5, "Medium"),
    ("Database SQL Lab", "Lab", 5, 2.0, "High"),
    ("Software Requirements Report", "Project", 7, 3.0, "Medium"),
    ("Computer Organization Quiz", "Quiz", 8, 1.0, "Low"),
    ("Operating Systems Assignment", "Assignment", 10, 2.5, "High"),
    ("Computer Networks Lab", "Lab", 12, 2.0, "Medium"),
    ("Web Engineering Project", "Project", 14, 3.0, "Medium"),
    ("Artificial Intelligence Quiz", "Quiz", 16, 1.0, "Low"),
    ("Cyber Security Research", "Project", 18, 3.0, "High"),
]


def seed_test1_account_once(user_id, db_path=None):
    connection = get_connection(db_path)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS first_login_seed (
                user_id INTEGER NOT NULL,
                seed_key TEXT NOT NULL,
                completed_at TEXT DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, seed_key),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        connection.commit()

        connection.execute("BEGIN IMMEDIATE")

        user = connection.execute(
            "SELECT id, email FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if not user or user["email"].strip().lower() != TARGET_EMAIL:
            connection.rollback()
            return False

        marker = connection.execute(
            """
            SELECT 1 FROM first_login_seed
            WHERE user_id = ? AND seed_key = ?
            """,
            (user_id, "test1_initial_10_courses_10_tasks")
        ).fetchone()

        if marker:
            connection.rollback()
            return False

        today = date.today()

        for index, course_data in enumerate(COURSES):
            course_name, course_code, instructor = course_data

            cursor = connection.execute(
                """
                INSERT INTO courses
                    (user_id, course_name, course_code, instructor)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, course_name, course_code, instructor)
            )
            course_id = cursor.lastrowid

            title, task_type, days, hours, priority = TASKS[index]

            connection.execute(
                """
                INSERT INTO tasks
                    (user_id, course_id, title, description, task_type,
                     due_date, estimated_hours, priority)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    course_id,
                    title,
                    f"Starter academic task for {course_name}.",
                    task_type,
                    (today + timedelta(days=days)).isoformat(),
                    hours,
                    priority
                )
            )

        connection.execute(
            """
            INSERT INTO first_login_seed (user_id, seed_key)
            VALUES (?, ?)
            """,
            (user_id, "test1_initial_10_courses_10_tasks")
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
