import jwt
from sqlalchemy.orm import Session

from app.core import ErrorMessage
from app.core.config import APP_ENV
from app.core.exceptions import AuthenticationException
from app.core.logger import ServiceLogger
from app.core.security.token.jwt import decode_access_token

from app.integrations.google.client import verify_google_token
from app.services.user import get_or_create_user, get_current_user

logger = ServiceLogger("auth")


def authenticate_google_user(token: str, db: Session):
    logger.info(
        "Google authentication started",
        action="authenticate_google_user",
        environment=APP_ENV,
    )

    try:
        idinfo = verify_google_token(token)

    except ValueError:
        logger.warning(
            "Invalid Google token",
            action="authenticate_google_user",
        )
        raise AuthenticationException(ErrorMessage.INVALID_TOKEN)

    logger.info(
        "Google authentication successful",
        action="authenticate_google_user",
        user_id=idinfo.get("sub"),
    )

    return get_or_create_user(
      db=db,
      google_id=idinfo["sub"],
      email=idinfo["email"],
      name=idinfo.get("name", ""),
      email_verified=idinfo.get("email_verified") is True,
    )


def authenticate_access_token(access_token: str, db: Session):
    logger.info(
        "Access token authentication started",
        action="authenticate_access_token",
    )

    try:
        user_id = decode_access_token(access_token)

    except jwt.ExpiredSignatureError:
        logger.warning(
            "Access token expired",
            action="authenticate_access_token",
        )
        raise AuthenticationException(ErrorMessage.ACCESS_TOKEN_EXPIRED)

    if user_id is None:
        logger.warning(
            "Invalid access token",
            action="authenticate_access_token",
        )
        raise AuthenticationException(ErrorMessage.INVALID_TOKEN)

    user = get_current_user(
        db=db,
        user_id=user_id,
    )

    if user is None:
        logger.warning(
            "User not found for access token",
            action="authenticate_access_token",
            user_id=user_id,
        )
        raise AuthenticationException(ErrorMessage.INVALID_TOKEN)

    return user