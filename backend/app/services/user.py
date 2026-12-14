from app.core.security.password import hash_password, verify_password
from sqlalchemy.orm import Session
from fastapi import UploadFile
from app.models import User, UserAuth
from app.core.logger import ServiceLogger
from app.repositories.user import (
    add as add_user,
    get_by_email,
    delete,
    get_by_google_id,
    get_by_id,
    create,
    update as update_user,
)
from app.repositories.user_auth import (
    add as add_user_auth,
)
from app.services.avatar import (
    upload_avatar,
    delete_avatar,
    extract_avatar_public_id,
)
from app.core.exceptions import (
    AuthenticationException,
    UserAlreadyExistsException,
    InvalidUserNameException,
)
from app.repositories.user_auth import get_by_user_id
from app.services.password import verify_password_security
from app.core.error_messages import ErrorMessage

logger = ServiceLogger("user_service")


def get_or_create_user(
    db: Session,
    google_id: str,
    email: str,
    name: str,
    email_verified: bool,
) -> User:
    logger.info(
        "Getting or creating user",
        action="get_or_create_user",
        google_id=google_id,
    )

    # Check whether this Google account is already linked.
    user = get_by_google_id(
        db=db,
        google_id=google_id,
    )

    if user:
        logger.info(
            "Existing Google user found",
            action="get_or_create_user",
            user_id=user.id,
        )
        return user

    # Check whether a user with this email already exists.
    user = get_by_email(
        db=db,
        email=email,
    )

    if user:
        if not email_verified:
            raise AuthenticationException(ErrorMessage.INVALID_TOKEN)

        if user.google_id and user.google_id != google_id:
            raise AuthenticationException(ErrorMessage.INVALID_TOKEN)

        user.google_id = google_id
        db.commit()
        db.refresh(user)

        logger.info(
            "Google account linked to existing user",
            action="get_or_create_user",
            user_id=user.id,
        )

        return user

    # Create a new user if no matching account exists.
    user = User(
        google_id=google_id,
        email=email,
        name=name,
    )

    user = create(
        db=db,
        user=user,
    )

    logger.info(
        "New user created",
        action="get_or_create_user",
        user_id=user.id,
    )

    return user


def get_current_user(
    db: Session,
    user_id: int,
) -> User | None:
    logger.info(
        "Fetching current user",
        action="get_current_user",
        user_id=user_id,
    )

    user = get_by_id(
        db=db,
        user_id=user_id,
    )

    logger.info(
        "Current user fetched",
        action="get_current_user",
        user_id=user_id,
        found=user is not None,
    )

    return user


def register_user(
    db: Session,
    email: str,
    name: str,
    password: str,
) -> User:
    verify_password_security(password)
    logger.info(
        "Registering new user",
        action="register_user",
    )

    existing_user = get_by_email(
        db=db,
        email=email,
    )

    if existing_user is not None:
        logger.warning(
            "User registration rejected",
            action="register_user",
            reason="email_already_exists",
        )
        raise UserAlreadyExistsException("Email already registered")

    try:
        user = User(
            email=email,
            name=name,
            google_id=None,
        )

        user = add_user(
            db=db,
            user=user,
        )

        password_hash = hash_password(password)

        user_auth = UserAuth(
            user_id=user.id,
            password_hash=password_hash,
        )

        add_user_auth(
            db=db,
            user_auth=user_auth,
        )

        db.commit()
        db.refresh(user)

    except Exception:
        db.rollback()
        raise

    logger.info(
        "User registered successfully",
        action="register_user",
        user_id=user.id,
    )

    return user


def login_user(
    db: Session,
    email: str,
    password: str,
) -> User:
    logger.info(
        "User login started",
        action="login_user",
    )

    user = get_by_email(
        db=db,
        email=email,
    )

    if user is None:
        logger.warning(
            "User login failed",
            action="login_user",
            reason="invalid_credentials",
        )
        raise AuthenticationException("Invalid email or password")

    user_auth = get_by_user_id(
        db=db,
        user_id=user.id,
    )

    if user_auth is None:
        logger.warning(
            "User login failed",
            action="login_user",
            reason="auth_credentials_not_found",
            user_id=user.id,
        )
        raise AuthenticationException("Invalid email or password")

    if not verify_password(
        password,
        user_auth.password_hash,
    ):
        logger.warning(
            "User login failed",
            action="login_user",
            reason="invalid_credentials",
            user_id=user.id,
        )
        raise AuthenticationException("Invalid email or password")

    logger.info(
        "User login successful",
        action="login_user",
        user_id=user.id,
    )

    return user


def delete_user(
    db: Session,
    user: User,
) -> None:
    logger.info(
        "Deleting user account",
        action="delete_user",
        user_id=user.id,
    )

    delete(
        db=db,
        user=user,
    )

    logger.info(
        "User account deleted",
        action="delete_user",
        user_id=user.id,
    )


def update_user_profile(
    db: Session,
    user: User,
    name: str | None = None,
    avatar_file: UploadFile | None = None,
) -> User:
    logger.info(
        "Updating user profile",
        action="update_user_profile",
        user_id=user.id,
    )

    update_data = {}

    if name is not None:
        name = name.strip()

        if not name:
            raise InvalidUserNameException("Name cannot be empty")

        update_data["name"] = name

    new_avatar = None
    old_avatar_public_id = None

    if avatar_file is not None:
        old_avatar_public_id = extract_avatar_public_id(user.avatar_url)

        new_avatar = upload_avatar(avatar_file)
        update_data["avatar_url"] = new_avatar["url"]

    if not update_data:
        return user

    try:
        user = update_user(
            db=db,
            user=user,
            **update_data,
        )

    except Exception:
        if new_avatar:
            try:
                delete_avatar(new_avatar["public_id"])
            except Exception:
                logger.exception(
                    "Failed to delete newly uploaded avatar",
                    action="cleanup_avatar",
                    user_id=user.id,
                )

        raise

    if old_avatar_public_id:
        try:
            delete_avatar(old_avatar_public_id)
        except Exception:
            logger.exception(
                "Failed to delete previous avatar",
                action="delete_previous_avatar",
                user_id=user.id,
            )

    logger.info(
        "User profile updated",
        action="update_user_profile",
        user_id=user.id,
    )

    return user


def remove_user_avatar(
    db: Session,
    user: User,
) -> User:
    logger.info(
        "Removing user avatar",
        action="remove_user_avatar",
        user_id=user.id,
    )

    if not user.avatar_url:
        return user

    public_id = extract_avatar_public_id(user.avatar_url)

    user = update_user(
        db=db,
        user=user,
        avatar_url=None,
    )

    if public_id:
        try:
            delete_avatar(public_id)
        except Exception:
            logger.exception(
                "Failed to delete avatar from Cloudinary",
                action="remove_user_avatar",
                user_id=user.id,
            )

    logger.info(
        "User avatar removed",
        action="remove_user_avatar",
        user_id=user.id,
    )

    return user
