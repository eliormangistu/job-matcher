from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from app.core import ErrorMessage, StatusCode, SuccessMessage
from app.core.security.cookies import (
    delete_access_token_cookie,
    delete_csrf_token_cookie,
    set_access_token_cookie,
    set_csrf_token_cookie,
)
from app.core.security.csrf import generate_csrf_token, require_csrf_token
from app.core.security.token.jwt import create_access_token
from app.db.session import get_db
from app.middleware.rate_limit import is_auth_action_allowed, is_login_allowed
from app.schemas.requests.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
)
from app.schemas.responses.auth import AuthDataResponse
from app.schemas.responses.base import BaseResponse
from app.services.auth import verify_access_token, verify_google_token
from app.services.password_reset import (
    request_password_reset,
    reset_password,
)
from app.services.user import delete_user, get_or_create_user, login_user, register_user

router = APIRouter(
    prefix="/auth",
    tags=["authentication"],
)


@router.post("/google_login")
def google_login(
    response: Response,
    idinfo=Depends(verify_google_token),
    db: Session = Depends(get_db),
):
    user = get_or_create_user(
        db=db,
        google_id=idinfo["sub"],
        email=idinfo["email"],
        name=idinfo.get("name", ""),
    )

    access_token = create_access_token(
        user_id=user.id,
    )

    csrf_token = generate_csrf_token()

    set_access_token_cookie(
        response=response,
        access_token=access_token,
    )

    set_csrf_token_cookie(
        response=response,
        csrf_token=csrf_token,
    )

    return BaseResponse[AuthDataResponse](
        True,
        StatusCode.OK,
        SuccessMessage.LOGIN_SUCCESSFUL,
        AuthDataResponse(
            token_type="bearer",
        ),
    )


@router.post("/login")
def login(
    http_request: Request,
    response: Response,
    request: LoginRequest,
    db: Session = Depends(get_db),
):
    if not is_login_allowed(
        request=http_request,
        email=request.email,
        device_id=request.device_id,
    ):
        response.status_code = StatusCode.TOO_MANY_REQUESTS
        return BaseResponse(
            False,
            StatusCode.TOO_MANY_REQUESTS,
            ErrorMessage.TOO_MANY_REQUESTS,
            None,
        )

    user = login_user(
        db=db,
        email=request.email,
        password=request.password,
    )

    access_token = create_access_token(user_id=user.id)

    csrf_token = generate_csrf_token()

    set_access_token_cookie(
        response=response,
        access_token=access_token,
    )

    set_csrf_token_cookie(
        response=response,
        csrf_token=csrf_token,
    )

    return BaseResponse[AuthDataResponse](
        True,
        StatusCode.OK,
        SuccessMessage.LOGIN_SUCCESSFUL,
        AuthDataResponse(
            token_type="bearer",
        ),
    )


@router.post("/register")
def register(
    http_request: Request,
    response: Response,
    request: RegisterRequest,
    db: Session = Depends(get_db),
):
    if not is_auth_action_allowed(
        action="register",
        request=http_request,
        email=request.email,
        device_id=request.device_id,
    ):
        response.status_code = StatusCode.TOO_MANY_REQUESTS
        return BaseResponse(
            False,
            StatusCode.TOO_MANY_REQUESTS,
            ErrorMessage.TOO_MANY_REQUESTS,
            None,
        )

    user = register_user(
        db=db,
        email=request.email,
        name=request.name,
        password=request.password,
    )

    access_token = create_access_token(
        user_id=user.id,
    )

    csrf_token = generate_csrf_token()

    set_access_token_cookie(
        response=response,
        access_token=access_token,
    )

    set_csrf_token_cookie(
        response=response,
        csrf_token=csrf_token,
    )

    return BaseResponse[AuthDataResponse](
        True,
        StatusCode.OK,
        SuccessMessage.REGISTRATION_SUCCESSFUL,
        AuthDataResponse(
            token_type="bearer",
        ),
    )


@router.post("/logout")
def logout(
    response: Response,
    user=Depends(verify_access_token),
    _: None = Depends(require_csrf_token),
):
    delete_access_token_cookie(response)
    delete_csrf_token_cookie(response)

    return BaseResponse(
        True,
        StatusCode.OK,
        SuccessMessage.LOGOUT_SUCCESSFUL,
        None,
    )


@router.delete("/delete")
def delete_account(
    response: Response,
    user=Depends(verify_access_token),
    _: None = Depends(require_csrf_token),
    db: Session = Depends(get_db),
):
    delete_user(
        db=db,
        user=user,
    )

    delete_access_token_cookie(response)
    delete_csrf_token_cookie(response)

    return BaseResponse(
        True,
        StatusCode.OK,
        SuccessMessage.ACCOUNT_DELETED,
        None,
    )


@router.post("/forgot-password")
def forgot_password(
    http_request: Request,
    request: ForgotPasswordRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    if not is_auth_action_allowed(
        action="forgot_password",
        request=http_request,
        email=request.email,
        device_id=request.device_id,
    ):
        response.status_code = StatusCode.TOO_MANY_REQUESTS
        return BaseResponse(
            False,
            StatusCode.TOO_MANY_REQUESTS,
            ErrorMessage.TOO_MANY_REQUESTS,
            None,
        )

    request_password_reset(
        db=db,
        email=request.email,
    )

    return BaseResponse(
        True,
        StatusCode.OK,
        SuccessMessage.PASSWORD_RESET_REQUESTED,
        None,
    )


@router.post("/reset-password")
def confirm_password_reset(
    request: ResetPasswordRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    success = reset_password(
        db=db,
        token=request.token,
        new_password=request.new_password,
    )

    if not success:
        response.status_code = StatusCode.BAD_REQUEST
        return BaseResponse(
            False,
            StatusCode.BAD_REQUEST,
            ErrorMessage.INVALID_OR_EXPIRED_RESET_TOKEN,
            None,
        )

    return BaseResponse(
        True,
        StatusCode.OK,
        SuccessMessage.PASSWORD_RESET_SUCCESSFUL,
        None,
    )
