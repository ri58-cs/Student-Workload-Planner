from app.auth.service import register_user, authenticate_user
from app.repositories.course_repository import (
    add_course, get_courses, delete_course
)
from app.repositories.task_repository import (
    add_task, get_tasks, update_task_status, delete_task
)
from datetime import date, timedelta


def test_user_registration_and_login(test_db):
    success, message = register_user(
        "Test Student",
        "test@example.com",
        "Secure@123",
        test_db
    )

    assert success

    account = authenticate_user(
        "test@example.com",
        "Secure@123",
        test_db
    )

    assert account is not None
    assert account["email"] == "test@example.com"


def test_duplicate_registration(test_db):
    register_user("Student", "duplicate@example.com", "Secure@123", test_db)

    success, message = register_user(
        "Student Two",
        "duplicate@example.com",
        "Secure@123",
        test_db
    )

    assert not success


def test_course_and_task_management(test_db):
    register_user("Student", "course@example.com", "Secure@123", test_db)

    course_id = add_course(
        1, "Database Systems", "CS301", "Instructor", test_db
    )

    courses = get_courses(1, test_db)
    assert len(courses) == 1

    task_id = add_task(
        1,
        course_id,
        "SQL Assignment",
        (date.today() + timedelta(days=5)).isoformat(),
        "Practice queries",
        "Assignment",
        3,
        "Medium",
        test_db
    )

    tasks = get_tasks(1, test_db)

    assert len(tasks) == 1
    assert tasks[0]["title"] == "SQL Assignment"

    assert update_task_status(
        1, task_id, "Completed", test_db
    )

    tasks = get_tasks(1, test_db)
    assert tasks[0]["status"] == "Completed"

    assert delete_task(1, task_id, test_db)
    assert len(get_tasks(1, test_db)) == 0

    assert delete_course(1, course_id, test_db)
    assert len(get_courses(1, test_db)) == 0


def test_user_data_is_isolated(test_db):
    register_user("Student One", "one@example.com", "Secure@123", test_db)
    register_user("Student Two", "two@example.com", "Secure@123", test_db)

    add_course(1, "Computer Science", "CS101", "", test_db)

    assert len(get_courses(1, test_db)) == 1
    assert len(get_courses(2, test_db)) == 0
