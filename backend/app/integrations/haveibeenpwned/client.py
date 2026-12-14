import hashlib
import re

import httpx

from app.core.config import HIBP_URL
from app.core.exceptions import HIBPUnavailableException
from app.core.logger import ServiceLogger


logger = ServiceLogger("haveibeenpwned")

TIMEOUT = 5.0

HASH_PREFIX_LENGTH = 5
HASH_SUFFIX_LENGTH = 35


class HIBPClient:
    def __init__(self):
        self.client = httpx.Client(timeout=TIMEOUT)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.client.close()

    def is_password_pwned(self, password: str) -> bool:
        password_hash = hashlib.sha1(
            password.encode("utf-8"),
            usedforsecurity=False,
        ).hexdigest().upper()

        prefix = password_hash[:HASH_PREFIX_LENGTH]
        suffix = password_hash[HASH_PREFIX_LENGTH:]

        try:
            response = self.client.get(
                f"{HIBP_URL}{prefix}",
                headers={"Add-Padding": "true"},
            )
            response.raise_for_status()

        except httpx.HTTPError as exc:
            raise HIBPUnavailableException() from exc

        for line in response.text.splitlines():
            hash_suffix, separator, count = line.partition(":")

            if not separator:
                continue

            if not re.fullmatch(
                rf"[A-F0-9]{{{HASH_SUFFIX_LENGTH}}}",
                hash_suffix,
            ):
                continue

            try:
                count = int(count)
            except ValueError:
                continue

            if count > 0 and hash_suffix == suffix:
                return True

        return False