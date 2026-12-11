from fastapi import Request
from redis.exceptions import RedisError

from app.core.security.cookies import ACCESS_TOKEN_COOKIE, CSRF_TOKEN_COOKIE
from app.middleware.rate_limit import limiter

REGISTER_BODY = {
    "email": "user@example.com",
    "name": "Test User",
    "password": "password123",
    "device_id": "device-id-123456",
}

FORGOT_PASSWORD_BODY = {
    "email": "user@example.com",
    "device_id": "device-id-123456",
}


def test_logout_with_csrf_clears_both_cookies(authenticated_client):
    response = authenticated_client.post("/auth/logout")
    set_cookie_headers = response.headers.get_list("set-cookie")

    assert response.status_code == 200
    assert any(
        header.lower().startswith(f"{ACCESS_TOKEN_COOKIE}=")
        and "max-age=0" in header.lower()
        for header in set_cookie_headers
    )
    assert any(
        header.lower().startswith(f"{CSRF_TOKEN_COOKIE}=")
        and "max-age=0" in header.lower()
        for header in set_cookie_headers
    )


def test_logout_without_csrf_returns_403_and_preserves_access_cookie(
    authenticated_client,
):
    access_token = authenticated_client.cookies.get(ACCESS_TOKEN_COOKIE)
    del authenticated_client.headers["X-CSRF-Token"]

    response = authenticated_client.post("/auth/logout")

    assert response.status_code == 403
    assert authenticated_client.cookies.get(ACCESS_TOKEN_COOKIE) == access_token


def test_register_and_forgot_password_return_429_at_email_limit(
    client,
    monkeypatch,
):
    class CounterRedis:
        def __init__(self):
            self.counts = {
                "register:email:user@example.com": 5,
                "forgot_password:email:user@example.com": 5,
            }

        def incr(self, key):
            self.counts[key] = self.counts.get(key, 0) + 1
            return self.counts[key]

        def expire(self, key, seconds):
            return True

        def ttl(self, key):
            return -1

    monkeypatch.setattr(limiter, "redis_client", CounterRedis())

    register_response = client.post("/auth/register", json=REGISTER_BODY)
    forgot_password_response = client.post(
        "/auth/forgot-password",
        json=FORGOT_PASSWORD_BODY,
    )

    assert register_response.status_code == 429
    assert forgot_password_response.status_code == 429


def test_auth_rate_limits_use_separate_keys_and_sixty_second_windows(
    monkeypatch,
):
    class CounterRedis:
        def __init__(self):
            self.keys = []
            self.expirations = []

        def incr(self, key):
            self.keys.append(key)
            return 1

        def expire(self, key, seconds):
            self.expirations.append((key, seconds))
            return True

        def ttl(self, key):
            return -1

    fake_redis = CounterRedis()
    monkeypatch.setattr(limiter, "redis_client", fake_redis)
    request = Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "POST",
            "scheme": "http",
            "path": "/auth/register",
            "raw_path": b"/auth/register",
            "query_string": b"",
            "headers": [],
            "client": ("192.0.2.1", 12345),
            "server": ("testserver", 80),
        }
    )

    assert limiter.is_auth_action_allowed(
        "register",
        request,
        " User@Example.com ",
        "device-id-123456",
    )
    assert fake_redis.keys == [
        "register:ip:192.0.2.1",
        "register:email:user@example.com",
        "register:device:device-id-123456",
    ]
    assert all(seconds == 60 for _, seconds in fake_redis.expirations)


def test_stale_login_counter_without_ttl_is_given_expiry(monkeypatch):
    class CounterRedis:
        def __init__(self):
            self.counts = {"login:ip:192.0.2.1": 5}
            self.expirations = []

        def incr(self, key):
            self.counts[key] = self.counts.get(key, 0) + 1
            return self.counts[key]

        def ttl(self, key):
            return -1

        def expire(self, key, seconds):
            self.expirations.append((key, seconds))
            return True

    fake_redis = CounterRedis()
    monkeypatch.setattr(limiter, "redis_client", fake_redis)
    request = Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "POST",
            "scheme": "http",
            "path": "/auth/login",
            "raw_path": b"/auth/login",
            "query_string": b"",
            "headers": [],
            "client": ("192.0.2.1", 12345),
            "server": ("testserver", 80),
        }
    )

    assert not limiter.is_login_allowed(
        request,
        "user@example.com",
        "device-id-123456",
    )
    assert fake_redis.expirations == [("login:ip:192.0.2.1", 60)]


def test_redis_failure_blocks_login_but_keeps_jobs_available(
    client,
    monkeypatch,
):
    class UnavailableRedis:
        def incr(self, key):
            raise RedisError("Redis unavailable")

    monkeypatch.setattr(limiter, "redis_client", UnavailableRedis())

    login_response = client.post(
        "/auth/login",
        json={
            "email": "user@example.com",
            "password": "password123",
            "device_id": "device-id-123456",
        },
    )
    jobs_response = client.get("/jobs")

    assert login_response.status_code == 429
    assert jobs_response.status_code == 200


def test_global_rate_limit_remains_fail_open_when_redis_fails(monkeypatch):
    class UnavailableRedis:
        def incr(self, key):
            raise RedisError("Redis unavailable")

    monkeypatch.setattr(limiter, "redis_client", UnavailableRedis())

    assert limiter.is_allowed("192.0.2.1")
