from typing import Literal

from fastapi import Request
from redis.exceptions import RedisError

from app.services.redis import RedisService
from app.core.config import (
    AI_ACTION_LIMIT,
    AI_ACTION_WINDOW_SECONDS,
    RATE_LIMIT,
    RATE_LIMIT_WINDOW_SECONDS,
)
from app.core.logger import ServiceLogger
from app.middleware.client_ip import get_client_ip

logger = ServiceLogger("rate_limit")
AuthRateLimitAction = Literal["login", "register", "forgot_password"]
AIAction = Literal["cv_upload", "cv_refresh"]


def _increment_with_expiry(key: str, window_seconds: int) -> int:
    current_count = RedisService.increment(key)

    if current_count == 1 or RedisService.get_ttl(key) == -1:
        RedisService.expire(key, window_seconds)

    return current_count


def is_allowed(client_id: str) -> bool:

    key = f"rate_limit:{client_id}"

    try:
        current_count = _increment_with_expiry(key, RATE_LIMIT_WINDOW_SECONDS)

    except RedisError as exc:
        logger.exception(
        "Redis operation failed",
        action="is_allowed",
        error_type=type(exc).__name__,
        error=str(exc),
        )
        return True

    allowed = current_count <= RATE_LIMIT

    logger.info(
        "Rate limit checked",
        action="is_allowed",
        count=current_count,
        limit=RATE_LIMIT,
        allowed=allowed,
    )

    if not allowed:
        logger.warning(
            "Rate limit exceeded",
            action="is_allowed",
            count=current_count,
            limit=RATE_LIMIT,
        )

    return allowed


def _is_auth_action_allowed(
    action: AuthRateLimitAction,
    request: Request,
    email: str,
    device_id: str,
) -> bool:
    client_ip = get_client_ip(request)
    normalized_email = email.strip().lower()

    limits = [
        (f"{action}:ip:{client_ip}", 5),
        (f"{action}:email:{normalized_email}", 5),
        (f"{action}:device:{device_id}", 10),
    ]

    for key, limit in limits:
        try:
            current_count = _increment_with_expiry(key, 60)

            if current_count > limit:
                logger.warning(
                    "Authentication rate limit exceeded",
                    action="_is_auth_action_allowed",
                    route=action,
                    limit=limit,
                )
                return False

        except RedisError as exc:
           logger.exception(
        "Redis operation failed",
        action="_is_auth_action_allowed",
        route=action,
        error_type=type(exc).__name__,
        error=str(exc),
           )
           return False

    return True


def is_login_allowed(
    request: Request,
    email: str,
    device_id: str,
) -> bool:
    return _is_auth_action_allowed(
        action="login",
        request=request,
        email=email,
        device_id=device_id,
    )


def is_auth_action_allowed(
    action: Literal["register", "forgot_password"],
    request: Request,
    email: str,
    device_id: str,
) -> bool:
    return _is_auth_action_allowed(
        action=action,
        request=request,
        email=email,
        device_id=device_id,
    )


def is_ai_action_allowed(
    action: AIAction,
    request: Request,
    user_id: int,
) -> bool:
    client_ip = get_client_ip(request)
    limits = [
        (f"{action}:ip:{client_ip}", AI_ACTION_LIMIT),
        (f"{action}:user:{user_id}", AI_ACTION_LIMIT),
    ]

    for key, limit in limits:
        try:
            current_count = _increment_with_expiry(key, AI_ACTION_WINDOW_SECONDS)

            if current_count > limit:
                logger.warning(
                    "AI action rate limit exceeded",
                    action="is_ai_action_allowed",
                    route=action,
                    limit=limit,
                )
                return False

        except RedisError as exc:
           logger.exception(
        "Redis operation failed",
        action="is_ai_action_allowed",
        route=action,
        error_type=type(exc).__name__,
        error=str(exc),
           )
           return False

    return True
