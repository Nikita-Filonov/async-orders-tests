import httpx
from pydantic import BaseModel

from config import settings
from tools.logger import get_logger
from tools.reporting import report_http

logger = get_logger(__name__)


def build_http_client(base_url: str) -> httpx.Client:
    return httpx.Client(
        base_url=f"{base_url.rstrip('/')}/api/v1/",
        timeout=settings.request_timeout_seconds,
        event_hooks={"response": [_log_response]},
        trust_env=False,
    )


def _log_response(response: httpx.Response) -> None:
    response.read()
    logger.info("%s %s -> %s", response.request.method, response.request.url, response.status_code)
    report_http(response)


class HTTPClient:
    def __init__(self, client: httpx.Client) -> None:
        self._client = client

    def get(self, path: str, *, timeout: float | None = None) -> httpx.Response:
        return self._client.get(path, timeout=timeout or self._client.timeout)

    def post(self, path: str, request: BaseModel) -> httpx.Response:
        return self._client.post(path, json=request.model_dump(mode="json"))
