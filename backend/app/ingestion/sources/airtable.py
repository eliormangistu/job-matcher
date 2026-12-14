import re

from app.integrations.airtable.client import AirtableClient
from app.ingestion.sources.base import JobSource
from app.schemas.responses.airtable import (
    AirtableResponse,
    AirtableRow,
    AirtableColumn,
)
from app.core.logger import ServiceLogger
from app.core.config import AIRTABLE_VIEW_URL


logger = ServiceLogger("airtable")


class AirtableSource(JobSource):

    def fetch_data(self) -> AirtableResponse:
        logger.info(
            "Data fetch started",
            action="fetch_data",
        )

        try:
            browser_headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 "
                    "(KHTML, like Gecko) "
                    "Chrome/140.0 Safari/537.36"
                ),
                "Accept": (
                    "text/html,application/xhtml+xml,application/xml;q=0.9,"
                    "*/*;q=0.8"
                ),
                "Accept-Language": "en-US,en;q=0.9",
            }

            with AirtableClient() as client:

                response = client.get(
                    AIRTABLE_VIEW_URL,
                    headers=browser_headers,
                )

                html = response.text

                logger.info(
                    "Shared View loaded",
                    action="load_shared_view",
                    status_code=response.status_code,
                )

                url_match = re.search(
                    r'urlWithParams\s*[:=]\s*["\']([^"\']+)["\']',
                    html,
                )

                if not url_match:
                    with open(
                        "airtable_debug.html",
                        "w",
                        encoding="utf-8",
                    ) as file:
                        file.write(html)

                    logger.error(
                        "Airtable URL not found",
                        action="extract_url",
                        html_length=len(html),
                        has_url_with_params="urlWithParams" in html,
                    )

                    raise RuntimeError("Airtable URL not found")

                url = url_match.group(1)
                url = url.replace(r"\u002F", "/")
                url = url.replace(r"\u0026", "&")

                # Force JSON instead of Airtable's custom compact MessagePack format
                url = url.replace(
                    "allowMsgpackOfResult%22%3Atrue",
                    "allowMsgpackOfResult%22%3Afalse",
                )
                url = url.replace(
                    '"allowMsgpackOfResult":true',
                    '"allowMsgpackOfResult":false',
                )
                url = "https://airtable.com" + url

                # Extract dynamic pageLoadId and applicationId from the HTML
                page_load_match = re.search(
                    r'"pageLoadId"\s*:\s*"([^"]+)"',
                    html,
                )

                page_load_id = (
                    page_load_match.group(1)
                    if page_load_match
                    else "pgl1h6aelnBismusW"
                )

                app_id_match = re.search(
                    r'"x-airtable-application-id"\s*:\s*"([^"]+)"',
                    html,
                )

                app_id = (
                    app_id_match.group(1)
                    if app_id_match
                    else "appwewqLk7iUY4azc"
                )

                headers = {
                    "x-early-prefetch": "true",
                    "x-user-locale": "en",
                    "x-airtable-application-id": app_id,
                    "x-airtable-page-load-id": page_load_id,
                    "x-airtable-client-document-visibility-state": "visible",
                    "X-Requested-With": "XMLHttpRequest",
                    "x-airtable-inter-service-client": "webClient",
                    "x-airtable-accept-msgpack": "false",
                    "x-time-zone": "Asia/Jerusalem",
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 "
                        "(KHTML, like Gecko) "
                        "Chrome/140.0 Safari/537.36"
                    ),
                    "Accept": "application/json, text/plain, */*",
                    "Referer": AIRTABLE_VIEW_URL,
                    "Origin": "https://airtable.com",
                }

                logger.info(
                    "Data request started",
                    action="request",
                )

                data_response = client.get(
                    url,
                    headers=headers,
                )

                logger.info(
                    "Data request completed",
                    action="request",
                    status_code=data_response.status_code,
                    content_type=data_response.headers.get(
                        "Content-Type",
                        "",
                    ),
                )

                data = AirtableResponse.model_validate(
                    data_response.json()
                )

                logger.info(
                    "Response parsed",
                    action="parse_response",
                )

                return data

        except Exception:
            logger.exception(
                "Data fetch failed",
                action="fetch_data",
            )
            raise

    def fetch_jobs(
        self,
        data: AirtableResponse,
    ) -> list[AirtableRow]:
        jobs = data.data.table.rows

        logger.info(
            "Jobs extracted",
            action="fetch_jobs",
            count=len(jobs),
        )

        return jobs

    def fetch_columns(
        self,
        data: AirtableResponse,
    ) -> list[AirtableColumn]:
        columns = data.data.table.columns

        logger.info(
            "Columns extracted",
            action="fetch_columns",
            count=len(columns),
        )

        return columns