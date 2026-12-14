from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core import ErrorMessage
from app.core.exceptions import AuthenticationException
from app.core.security.cookies import get_access_token_cookie
from app.db.session import get_db
from app.services.auth import (
    authenticate_access_token,
    authenticate_google_user,
)

security = HTTPBearer()


def verify_google_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    return authenticate_google_user(
        token=credentials.credentials,
        db=db,
    )


def verify_access_token(
    access_token: str | None = Depends(get_access_token_cookie),
    db: Session = Depends(get_db),
):
    if access_token is None:
        raise AuthenticationException(ErrorMessage.INVALID_TOKEN)

    return authenticate_access_token(
        access_token=access_token,
        db=db,
    )