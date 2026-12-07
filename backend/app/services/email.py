import resend

from app.core.config import (
    RESEND_API_KEY,
    RESEND_FROM_EMAIL,
)
from app.core.logger import ServiceLogger

logger = ServiceLogger("email")

resend.api_key = RESEND_API_KEY


def send_email(
    to: str,
    subject: str,
    html: str,
) -> bool:
    logger.info(
        "Email sending started",
        action="send_email",
    )

    try:
        response = resend.Emails.send(
            {
                "from": RESEND_FROM_EMAIL,
                "to": to,
                "subject": subject,
                "html": html,
            }
        )

        logger.info(
            "Email sent successfully",
            action="send_email",
        )

        return True

    except Exception:
        logger.exception(
            "Email sending failed",
            action="send_email",
        )
        return False
