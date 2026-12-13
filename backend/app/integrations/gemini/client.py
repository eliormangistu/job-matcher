from google import genai
from google.genai import types
from google.genai.errors import ClientError, ServerError

from app.core.config import GEMINI_MODELS, GEMINI_API_KEY
from app.core.exceptions import GeminiException
from app.core import ErrorMessage, StatusCode
from app.core.logger import ServiceLogger


logger = ServiceLogger("gemini")

client = genai.Client(api_key=GEMINI_API_KEY)


def gemini_generate_content(contents, response_schema):
    for attempt, model in enumerate(GEMINI_MODELS, start=1):
        logger.info(
            "Gemini request started",
            action="generate_content",
            model=model,
            attempt=attempt,
        )

        try:
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=response_schema,
                ),
            )

            logger.info(
                "Gemini request completed",
                action="generate_content",
                model=model,
                attempt=attempt,
            )

            return response

        except ClientError as exc:
            status_code = getattr(exc, "status_code", None)

            logger.warning(
                "Gemini client error",
                action="generate_content",
                model=model,
                status_code=status_code,
                attempt=attempt,
            )

            if status_code == StatusCode.TOO_MANY_REQUESTS:
                continue

            raise GeminiException(
                message=ErrorMessage.GEMINI_REQUEST_FAILED,
                status_code=StatusCode.BAD_GATEWAY,
            ) from exc

        except ServerError as exc:
            status_code = getattr(exc, "status_code", None)

            logger.warning(
                "Gemini server error - trying next model",
                action="generate_content",
                model=model,
                status_code=status_code,
                attempt=attempt,
            )

            continue

        except Exception as exc:
            logger.exception(
                "Unexpected Gemini error",
                action="generate_content",
                model=model,
                attempt=attempt,
            )

            raise GeminiException(
                message=ErrorMessage.AI_SERVICE_UNAVAILABLE,
                status_code=StatusCode.BAD_GATEWAY,
            ) from exc

    logger.error(
        "All Gemini models failed",
        action="generate_content",
        models=GEMINI_MODELS,
        attempt=attempt,
    )

    raise GeminiException(
        message=ErrorMessage.AI_SERVICE_UNAVAILABLE,
        status_code=StatusCode.SERVICE_UNAVAILABLE,
    )