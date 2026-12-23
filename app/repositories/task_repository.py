from app.database.db import get_connection

VALID_PRIORITIES = ("Low", "Medium", "High")
VALID_STATUSES = ("Pending", "In Progress", "Completed")


def add_task(user_id, course_id, title, due_date,
             description="", task_type="Assignment",
             estimated_hours=1, priority="Medium", db_path=None):

    if not title.strip():
        raise ValueError("Task title is required.")

    if priority not in VALID_PRIORITIES:
        raise ValueError("Invalid priority.")

    if estimated_hours <= 0:
        raise ValueError("Estimated hours must be greater than zero.")

    connection = get_connection(db_path)

    try:
        course = connection.execute(
            "SELECT id FROM courses WHERE id = ? AND user_id = ?",
            (course_id, user_id)
        ).fetchone()

        if course is None:
            raise ValueError("Course not found for this user.")

        cursor = connection.execute(
            """
            INSERT INTO tasks
            (user_id, course_id, title, description, task_type,
             due_date, estimated_hours, priority)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, course_id, title.strip(), description.strip(),
             task_type, due_date, estimated_hours, priority)
        )

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def get_tasks(user_id, db_path=None):
    connection = get_connection(db_path)
    try:
        rows = connection.execute(
            """
            SELECT tasks.*, courses.course_name
            FROM tasks
            JOIN courses ON tasks.course_id = courses.id
            WHERE tasks.user_id = ? AND courses.user_id = ?
            ORDER BY tasks.due_date ASC
            """,
            (user_id, user_id)
        ).fetchall()

        return [dict(row) for row in rows]
    finally:
        connection.close()


def update_task_status(user_id, task_id, status, db_path=None):
    if status not in VALID_STATUSES:
        raise ValueError("Invalid task status.")

    connection = get_connection(db_path)
    try:
        cursor = connection.execute(
            """
            UPDATE tasks
            SET status = ?
            WHERE id = ? AND user_id = ?
            """,
            (status, task_id, user_id)
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()


def update_task(user_id, task_id, title, due_date,
                description="", task_type="Assignment",
                estimated_hours=1, priority="Medium", db_path=None):

    if not title.strip():
        raise ValueError("Task title is required.")

    if priority not in VALID_PRIORITIES:
        raise ValueError("Invalid priority.")

    if estimated_hours <= 0:
        raise ValueError("Estimated hours must be greater than zero.")

    connection = get_connection(db_path)
    try:
        cursor = connection.execute(
            """
            UPDATE tasks
            SET title = ?, due_date = ?, description = ?,
                task_type = ?, estimated_hours = ?, priority = ?
            WHERE id = ? AND user_id = ?
            """,
            (title.strip(), due_date, description.strip(), task_type,
             estimated_hours, priority, task_id, user_id)
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()


def delete_task(user_id, task_id, db_path=None):
    connection = get_connection(db_path)
    try:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()
