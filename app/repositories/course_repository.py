from app.database.db import get_connection


def add_course(user_id, course_name, course_code="", instructor="", db_path=None):
    course_name = course_name.strip()

    if not course_name:
        raise ValueError("Course name is required.")

    connection = get_connection(db_path)
    try:
        cursor = connection.execute(
            """
            INSERT INTO courses (user_id, course_name, course_code, instructor)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, course_name, course_code.strip(), instructor.strip())
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_courses(user_id, db_path=None):
    connection = get_connection(db_path)
    try:
        rows = connection.execute(
            "SELECT * FROM courses WHERE user_id = ? ORDER BY course_name",
            (user_id,)
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def update_course(user_id, course_id, course_name, course_code="", instructor="", db_path=None):
    if not course_name.strip():
        raise ValueError("Course name is required.")

    connection = get_connection(db_path)
    try:
        cursor = connection.execute(
            """
            UPDATE courses
            SET course_name = ?, course_code = ?, instructor = ?
            WHERE id = ? AND user_id = ?
            """,
            (course_name.strip(), course_code.strip(),
             instructor.strip(), course_id, user_id)
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()


def delete_course(user_id, course_id, db_path=None):
    connection = get_connection(db_path)
    try:
        cursor = connection.execute(
            "DELETE FROM courses WHERE id = ? AND user_id = ?",
            (course_id, user_id)
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()
