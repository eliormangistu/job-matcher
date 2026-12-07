from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.logger import ServiceLogger
from app.models.password_reset_token import PasswordResetToken


logger = ServiceLogger("password_reset_token_repository")


def get_by_token_hash(
    db: Session,
    token_hash: str,
) -> PasswordResetToken | None:
    logger.info(
        "Fetching password reset token",
        action="get_by_token_hash",
    )

    token = db.scalar(
        select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash)
    )

    logger.info(
        "Password reset token lookup completed",
        action="get_by_token_hash",
        found=token is not None,
    )

    return token


def add(
    db: Session,
    token: PasswordResetToken,
) -> PasswordResetToken:
    logger.info(
        "Adding password reset token",
        action="add",
        user_id=token.user_id,
    )

    db.add(token)
    db.flush()

    logger.info(
        "Password reset token added",
        action="add",
        user_id=token.user_id,
    )

    return token


def delete_by_user_id(
    db: Session,
    user_id: int,
) -> None:
    logger.info(
        "Deleting password reset tokens",
        action="delete_by_user_id",
        user_id=user_id,
    )

    db.query(PasswordResetToken).filter(PasswordResetToken.user_id == user_id).delete(
        synchronize_session=False
    )

    logger.info(
        "Password reset tokens deleted",
        action="delete_by_user_id",
        user_id=user_id,
    )
