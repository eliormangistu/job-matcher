from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from app.api.router import api_router
from app.middleware.request_id import RequestIDMiddleware
from app.middleware.request_logging import RequestLoggingMiddleware
from app.core.exceptions import AppException
from app.core.exception_handlers import (
    app_exception_handler,
    validation_exception_handler,
    unexpected_exception_handler,
)
from app.middleware.rate_limit import RateLimitMiddleware
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import CORS_ORIGINS, APP_TITLE
from app.core.logger import configure_logging
from app.core.security.headers import SecurityHeadersMiddleware

configure_logging()

app = FastAPI(title=APP_TITLE)

app.add_middleware(SecurityHeadersMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RateLimitMiddleware)

app.add_middleware(RequestLoggingMiddleware)

app.add_middleware(RequestIDMiddleware)

app.add_exception_handler(AppException, app_exception_handler)

app.add_exception_handler(RequestValidationError, validation_exception_handler)

app.add_exception_handler(Exception, unexpected_exception_handler)

app.include_router(api_router)
