from app.core import ErrorMessage, StatusCode


class AppException(Exception):
    status_code = StatusCode.INTERNAL_SERVER_ERROR
    default_message = ErrorMessage.INTERNAL_SERVER_ERROR

    def __init__(self, message: str | None = None):
        self.message = message or self.default_message
        super().__init__(self.message)


class AuthenticationException(AppException):
    status_code = StatusCode.UNAUTHORIZED
    default_message = ErrorMessage.AUTHENTICATION_REQUIRED


class InvalidCSRFTokenException(AppException):
    status_code = StatusCode.FORBIDDEN
    default_message = ErrorMessage.INVALID_CSRF_TOKEN


class UserAlreadyExistsException(AppException):
    status_code = StatusCode.CONFLICT
    default_message = ErrorMessage.USER_ALREADY_EXISTS


class InvalidUserNameException(AppException):
    status_code = StatusCode.BAD_REQUEST
    default_message = ErrorMessage.INVALID_USER_NAME


class InvalidFileException(AppException):
    status_code = StatusCode.BAD_REQUEST
    default_message = ErrorMessage.INVALID_FILE


class JobNotFoundException(AppException):
    status_code = StatusCode.NOT_FOUND
    default_message = ErrorMessage.JOB_NOT_FOUND


class ExternalServiceException(AppException):
    status_code = StatusCode.BAD_GATEWAY


class GeminiException(ExternalServiceException):
    default_message = ErrorMessage.AI_SERVICE_UNAVAILABLE

    def __init__(
        self,
        message: str | None = None,
        status_code: int | None = None,
    ):
        super().__init__(message)

        if status_code is not None:
            self.status_code = status_code


class CloudinaryException(ExternalServiceException):
    default_message = ErrorMessage.IMAGE_SERVICE_UNAVAILABLE


class HIBPUnavailableException(ExternalServiceException):
    default_message = ErrorMessage.HIBP_SERVICE_UNAVAILABLE

class CompromisedPasswordException(AppException):
    status_code = StatusCode.BAD_REQUEST
    default_message = ErrorMessage.COMPROMISED_PASSWORD 