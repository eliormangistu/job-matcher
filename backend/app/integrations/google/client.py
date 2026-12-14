from google.auth.transport import requests
from google.oauth2 import id_token

from app.core.config import CLIENT_ID


def verify_google_token(token: str) -> dict:
    return id_token.verify_oauth2_token(
        token,
        requests.Request(),
        CLIENT_ID,
    )