from fastapi import Request
from redis.exceptions import RedisError

from app.middleware import client_ip
from app.middleware.rate_limit import limiter


def _request(peer_ip: str, forwarded_for: str | None = None) -> Request:
    headers = (
        [(b"x-forwarded-for", forwarded_for.encode("ascii"))] if forwarded_for else []
    )
    return Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "POST",
            "scheme": "https",
            "path": "/cv/refresh_matches",
            "raw_path": b"/cv/refresh_matches",
            "query_string": b"",
            "headers": headers,
            "client": (peer_ip, 12345),
            "server": ("testserver", 443),
        }
    )


def test_forwarded_ip_is_ignored_when_peer_is_not_trusted(monkeypatch):
    monkeypatch.setattr(client_ip, "TRUSTED_PROXY_IPS", ["10.0.0.0/8"])
    request = _request("192.0.2.10", "203.0.113.20")

    assert client_ip.get_client_ip(request) == "192.0.2.10"


def test_forwarded_ip_is_used_for_a_trusted_proxy(monkeypatch):
    monkeypatch.setattr(client_ip, "TRUSTED_PROXY_IPS", ["10.0.0.0/8"])
    request = _request("10.1.2.3", "203.0.113.20")

    assert client_ip.get_client_ip(request) == "203.0.113.20"


def test_ai_action_uses_separate_ip_and_user_keys(monkeypatch):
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

    assert limiter.is_ai_action_allowed(
        "cv_upload",
        _request("192.0.2.10"),
        42,
    )
    assert fake_redis.keys == [
        "cv_upload:ip:192.0.2.10",
        "cv_upload:user:42",
    ]
    assert all(seconds == 3600 for _, seconds in fake_redis.expirations)


def test_ai_action_is_blocked_when_redis_is_unavailable(monkeypatch):
    class UnavailableRedis:
        def incr(self, key):
            raise RedisError("Redis unavailable")

    monkeypatch.setattr(limiter, "redis_client", UnavailableRedis())

    assert not limiter.is_ai_action_allowed(
        "cv_refresh",
        _request("192.0.2.10"),
        42,
    )


def test_refresh_matches_returns_429_when_ai_limit_is_exceeded(
    authenticated_client,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.api.endpoints.cv.is_ai_action_allowed",
        lambda **kwargs: False,
    )

    response = authenticated_client.post("/cv/refresh_matches")

    assert response.status_code == 429
    assert response.json()["success"] is False


def test_upload_cv_returns_429_when_ai_limit_is_exceeded(
    authenticated_client,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.api.endpoints.cv.is_ai_action_allowed",
        lambda **kwargs: False,
    )

    response = authenticated_client.post(
        "/cv/upload_cv",
        files={
            "file": (
                "cv.pdf",
                b"%PDF-1.4",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 429
    assert response.json()["success"] is False
