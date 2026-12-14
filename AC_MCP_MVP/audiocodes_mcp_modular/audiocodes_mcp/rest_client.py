"""Low-level AudioCodes REST client. No MCP code belongs here."""
from typing import Any
import requests

from . import config


class AudioCodesRESTClient:
    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.auth = (config.DEVICE_USERNAME, config.DEVICE_PASSWORD)
        self.session.verify = config.VERIFY_TLS
        self.session.headers.update({"Accept": "application/json"})

    def get(self, endpoint: str, *, timeout: int | None = None) -> requests.Response:
        if not endpoint.startswith("/api/v1/") and endpoint != "/api/v1":
            raise ValueError("Only AudioCodes /api/v1 endpoints are allowed.")
        url = f"{config.DEVICE_BASE_URL}{endpoint}"
        response = self.session.get(
            url,
            timeout=timeout or config.REQUEST_TIMEOUT,
        )
        # Some devices report unsupported resources in an HTML body.
        if "Object Not Found" in response.text:
            return response
        response.raise_for_status()
        return response

    def get_json_or_text(self, endpoint: str) -> Any:
        response = self.get(endpoint)
        if "Object Not Found" in response.text:
            return {"status": "unsupported", "message": "Object Not Found"}
        try:
            return response.json()
        except ValueError:
            return response.text
