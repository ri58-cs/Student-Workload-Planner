from app.auth.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


def test_password_hashing():
    password = "Secure@123"
    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("Wrong@123", hashed)


def test_password_minimum_length():
    try:
        hash_password("short")
        assert False, "Short password should be rejected."
    except ValueError:
        assert True


def test_jwt_token():
    token = create_access_token(1, "test@example.com")
    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "1"
    assert payload["email"] == "test@example.com"


def test_invalid_token():
    assert decode_access_token("invalid.token.value") is None
