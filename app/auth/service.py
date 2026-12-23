from app.database.db import get_connection
from app.auth.security import (
    hash_password,
    verify_password,
    create_access_token
)


def register_user(name, email, password, db_path=None):
    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:
        return False, "All fields are required."

    if "@" not in email:
        return False, "Please enter a valid email address."

    try:
        password_hash = hash_password(password)
    except ValueError as error:
        return False, str(error)

    connection = get_connection(db_path)

    try:
        connection.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (name, email, password_hash)
        )
        connection.commit()
        return True, "Account created successfully."

    except Exception as error:
        if "UNIQUE constraint failed" in str(error):
            return False, "This email is already registered."
        raise

    finally:
        connection.close()


def authenticate_user(email, password, db_path=None):
    email = email.strip().lower()
    connection = get_connection(db_path)

    try:
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user is None or not verify_password(
            password, user["password_hash"]
        ):
            return None

        token = create_access_token(user["id"], user["email"])

        return {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "token": token
        }

    finally:
        connection.close()
