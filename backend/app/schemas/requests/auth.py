from pydantic import EmailStr, Field, field_validator

from .base import BaseRequest
from app.validations.password import validate_password


class RegisterRequest(BaseRequest):
    email: EmailStr
    name: str = Field(min_length=1, max_length=255)
    password: str
    device_id: str = Field(min_length=16, max_length=255)

    @field_validator("password")
    @classmethod
    def validate_password_field(cls, value: str) -> str:
        return validate_password(value)


class LoginRequest(BaseRequest):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
    device_id: str = Field(min_length=16, max_length=255)


class ForgotPasswordRequest(BaseRequest):
    email: EmailStr
    device_id: str = Field(min_length=16, max_length=255)


class ResetPasswordRequest(BaseRequest):
    token: str = Field(min_length=32, max_length=255)
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, value: str) -> str:
        return validate_password(value)