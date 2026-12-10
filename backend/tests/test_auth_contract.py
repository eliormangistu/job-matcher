from app.core.exceptions import AuthenticationException
from app.core.security.cookies import ACCESS_TOKEN_COOKIE
from app.core.security.token.jwt import create_access_token
from app.models.user import User


def test_login_rate_limit_returns_http_429(client, monkeypatch):
    monkeypatch.setattr(
        "app.api.endpoints.auth.is_login_allowed",
        lambda **kwargs: False,
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "user@example.com",
            "password": "password123",
            "device_id": "device-id-123456",
        },
    )

    assert response.status_code == 429
    assert response.json()["success"] is False
    assert response.json()["status_code"] == 429


def test_invalid_reset_token_returns_http_400(client):
    response = client.post(
        "/auth/reset-password",
        json={
            "token": "x" * 32,
            "new_password": "new-password123",
        },
    )

    assert response.status_code == 400
    assert response.json()["success"] is False
    assert response.json()["status_code"] == 400


def test_successful_login_remains_http_200(client, db, monkeypatch):
    user = User(email="user@example.com", name="Test User", google_id=None)
    db.add(user)
    db.commit()
    db.refresh(user)
    monkeypatch.setattr(
        "app.api.endpoints.auth.is_login_allowed",
        lambda **kwargs: True,
    )
    monkeypatch.setattr(
        "app.api.endpoints.auth.login_user",
        lambda **kwargs: user,
    )

    response = client.post(
        "/auth/login",
        json={
            "email": user.email,
            "password": "password123",
            "device_id": "device-id-123456",
        },
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert ACCESS_TOKEN_COOKIE in response.cookies


def test_invalid_login_remains_http_401(client, monkeypatch):
    monkeypatch.setattr(
        "app.api.endpoints.auth.is_login_allowed",
        lambda **kwargs: True,
    )

    def reject_login(**kwargs):
        raise AuthenticationException("Invalid email or password.")

    monkeypatch.setattr("app.api.endpoints.auth.login_user", reject_login)

    response = client.post(
        "/auth/login",
        json={
            "email": "user@example.com",
            "password": "wrong-password",
            "device_id": "device-id-123456",
        },
    )

    assert response.status_code == 401
    assert response.json()["success"] is False
    assert response.json()["message"] == "Invalid email or password."


def test_missing_user_after_token_validation_returns_http_404(
    client,
    db,
    monkeypatch,
):
    user = User(email="user@example.com", name="Test User", google_id=None)
    db.add(user)
    db.commit()
    db.refresh(user)
    client.cookies.set(ACCESS_TOKEN_COOKIE, create_access_token(user.id))
    monkeypatch.setattr(
        "app.api.endpoints.users.get_current_user",
        lambda **kwargs: None,
    )

    response = client.get("/users/get_user")

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["message"] == "User not found"
