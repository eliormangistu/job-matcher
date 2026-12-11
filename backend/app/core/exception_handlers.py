from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core import ErrorMessage, StatusCode
from app.core.exceptions import AppException
from app.core.logger import ServiceLogger
from app.schemas import BaseResponse


logger = ServiceLogger("exception_handler")


async def app_exception_handler(
    request: Request,
    exc: AppException,
):
    logger.warning(
        "Application exception",
        action="app_exception",
        path=request.url.path,
        exception=type(exc).__name__,
        status_code=exc.status_code,
    )

    response = BaseResponse(
        False,
        exc.status_code,
        exc.message,
        None,
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=response.model_dump(),
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    logger.warning(
        "Request validation failed",
        action="validation_exception",
        path=request.url.path,
    )

    response = BaseResponse(
        False,
        StatusCode.UNPROCESSABLE_ENTITY,
        ErrorMessage.INVALID_REQUEST,
        None,
    )

    return JSONResponse(
        status_code=StatusCode.UNPROCESSABLE_ENTITY,
        content=response.model_dump(),
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
):
    logger.exception(
        "Unexpected application error",
        action="unexpected_exception",
        path=request.url.path,
        exception=type(exc).__name__,
    )

    response = BaseResponse(
        False,
        StatusCode.INTERNAL_SERVER_ERROR,
        ErrorMessage.INTERNAL_SERVER_ERROR,
        None,
    )

    return JSONResponse(
        status_code=StatusCode.INTERNAL_SERVER_ERROR,
        content=response.model_dump(),
    )
