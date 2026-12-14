import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

from sqlalchemy.orm import Session

from app.core.config import FRONTEND_URL
from app.core.logger import ServiceLogger
from app.core.security.password import hash_password
from app.models.password import PasswordResetToken
from app.repositories.user import get_by_email
from app.repositories.user_auth import (
    get_by_user_id,
    add as add_user_auth,
)
from app.repositories.password import (
    add,
    get_by_token_hash,
    delete_by_user_id,
)
from app.services.email import send_email
from app.models.user_auth import UserAuth
from app.constants.auth import (
    TOKEN_EXPIRATION_MINUTES
)
from app.core.exceptions import CompromisedPasswordException
from app.integrations.haveibeenpwned.client import HIBPClient

logger = ServiceLogger("password")


def hash_reset_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def request_password_reset(
    db: Session,
    email: str,
) -> None:
    logger.info(
        "Password reset requested",
        action="request_password_reset",
    )

    user = get_by_email(
        db=db,
        email=email,
    )

    if user is None:
        logger.info(
            "Password reset skipped: user not found",
            action="request_password_reset",
        )
        return

    raw_token = secrets.token_urlsafe(32)
    token_hash = hash_reset_token(raw_token)

    reset_token = PasswordResetToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=(
            datetime.now(timezone.utc).replace(tzinfo=None)
            + timedelta(minutes=TOKEN_EXPIRATION_MINUTES)
        ),
    )

    try:
        delete_by_user_id(
            db=db,
            user_id=user.id,
        )

        add(
            db=db,
            token=reset_token,
        )

        db.commit()

        logger.info(
            "Password reset token created",
            action="request_password_reset",
            user_id=user.id,
        )

    except Exception:
        db.rollback()

        logger.exception(
            "Failed to create password reset token",
            action="request_password_reset",
            user_id=user.id,
        )
        raise

    reset_url = (
        f"{FRONTEND_URL.rstrip('/')}/reset-password?{urlencode({'token': raw_token})}"
    )

    email_sent = send_email(
        to=user.email,
        subject="Job Matcher - Password Reset",
        html=f"""
            <h2>Password Reset</h2>
            <p>We received a request to reset your password.</p>
            <p>
                <a href="{reset_url}">
                    Reset your password
                </a>
            </p>
            <p>This link expires in 10 minutes.</p>
            <p>If you did not request this, you can ignore this email.</p>
        """,
    )

    if not email_sent:
        logger.error(
            "Password reset email delivery failed",
            action="request_password_reset",
            user_id=user.id,
        )

        delete_by_user_id(
            db=db,
            user_id=user.id,
        )
        db.commit()
        return

    logger.info(
        "Password reset email request completed",
        action="request_password_reset",
        user_id=user.id,
    )


def reset_password(
    db: Session,
    token: str,
    new_password: str,
) -> bool:
    logger.info(
        "Password reset confirmation started",
        action="reset_password",
    )

    token_hash = hash_reset_token(token)

    reset_token = get_by_token_hash(
        db=db,
        token_hash=token_hash,
    )

    if reset_token is None or reset_token.expires_at <= datetime.now(
        timezone.utc
    ).replace(tzinfo=None):
        logger.warning(
            "Invalid or expired password reset token",
            action="reset_password",
        )
        return False

    # Preserve user_id before deleting the reset token.
    user_id = reset_token.user_id

    user_auth = get_by_user_id(
        db=db,
        user_id=user_id,
    )
    
    verify_password_security(new_password)

    try:
        password_hash = hash_password(new_password)

        if user_auth is None:
            user_auth = UserAuth(
                user_id=user_id,
                password_hash=password_hash,
            )

            add_user_auth(
                db=db,
                user_auth=user_auth,
            )
        else:
            user_auth.password_hash = password_hash

        delete_by_user_id(
            db=db,
            user_id=user_id,
        )

        db.commit()

    except Exception:
        db.rollback()

        logger.exception(
            "Password reset failed",
            action="reset_password",
            user_id=user_id,
        )
        raise

    logger.info(
        "Password reset completed successfully",
        action="reset_password",
        user_id=user_id,
    )

    return True


def verify_password_security(password: str) -> None:
    with HIBPClient() as hibp:
        if hibp.is_password_pwned(password):
            raise CompromisedPasswordException()