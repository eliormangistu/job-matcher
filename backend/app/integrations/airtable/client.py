import requests
from app.core.logger import ServiceLogger


logger = ServiceLogger("airtable")

class AirtableClient:
    def __init__(self):
        self.session = requests.Session()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.session.close()

    def get(
        self,
        url: str,
        headers: dict | None = None,
        timeout: tuple[int, int] = (5, 30),
    ) -> requests.Response:
        response = self.session.get(
            url,
            headers=headers,
            timeout=timeout,
        )

        response.raise_for_status()

        return response