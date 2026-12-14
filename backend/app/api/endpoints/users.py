from fastapi import (
    APIRouter,
    Depends,
    Response,
    UploadFile,
    File,
    Form,
)
from sqlalchemy.orm import Session
from app.core.exceptions import InvalidUserNameException
from ..dependencies.auth import verify_access_token
from app.core.security.csrf import require_csrf_token
from app.db.session import get_db
from app.schemas.responses.base import BaseResponse
from app.services.user import (
    get_current_user,
    update_user_profile as update,
    remove_user_avatar,
)
from app.core import StatusCode, SuccessMessage
from app.schemas.responses.user import UserData, UserResponse

from app.validations.files import (
    validate_avatar_filename,
    validate_avatar_content_type,
    validate_avatar_file,
)

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.get(
    "/get_user",
    response_model=BaseResponse[UserData],
)
def get_user(
    response: Response,
    user=Depends(verify_access_token),
    db: Session = Depends(get_db),
):
    current_user = get_current_user(
        db=db,
        user_id=user.id,
    )

    if current_user is None:
        response.status_code = StatusCode.NOT_FOUND
        return BaseResponse[UserData](
            False,
            StatusCode.NOT_FOUND,
            "User not found",
            None,
        )

    return BaseResponse[UserData](
        True,
        StatusCode.OK,
        SuccessMessage.USER_FETCHED,
        UserData(
            user=UserResponse.model_validate(
                current_user,
                from_attributes=True,
            )
        ),
    )


@router.patch(
    "/update_user_profile",
    response_model=BaseResponse[UserData],
)
async def update_user_profile(
    name: str | None = Form(default=None),
    avatar: UploadFile | None = File(default=None),
    user=Depends(verify_access_token),
    _: None = Depends(require_csrf_token),
    db: Session = Depends(get_db),
):
    if name is not None and not name.strip():
        raise InvalidUserNameException("Name cannot be empty")

    if avatar is not None:
        validate_avatar_filename(avatar.filename)
        validate_avatar_content_type(avatar.content_type)
        await validate_avatar_file(avatar)

    current_user = get_current_user(
        db=db,
        user_id=user.id,
    )

    if current_user is None:
        return BaseResponse[UserData](
            False,
            StatusCode.NOT_FOUND,
            "User not found",
            None,
        )

    updated_user = update(
        db=db,
        user=current_user,
        name=name,
        avatar_file=avatar,
    )

    return BaseResponse[UserData](
        True,
        StatusCode.OK,
        "Profile updated successfully",
        UserData(
            user=UserResponse.model_validate(
                updated_user,
                from_attributes=True,
            )
        ),
    )


@router.delete(
    "/delete_user_avatar",
    response_model=BaseResponse[UserData],
)
def delete_user_avatar(
    user=Depends(verify_access_token),
    _: None = Depends(require_csrf_token),
    db: Session = Depends(get_db),
):
    current_user = get_current_user(
        db=db,
        user_id=user.id,
    )

    if current_user is None:
        return BaseResponse[UserData](
            False,
            StatusCode.NOT_FOUND,
            "User not found",
            None,
        )

    updated_user = remove_user_avatar(
        db=db,
        user=current_user,
    )

    return BaseResponse[UserData](
        True,
        StatusCode.OK,
        "Avatar removed successfully",
        UserData(
            user=UserResponse.model_validate(
                updated_user,
                from_attributes=True,
            )
        ),
    )
