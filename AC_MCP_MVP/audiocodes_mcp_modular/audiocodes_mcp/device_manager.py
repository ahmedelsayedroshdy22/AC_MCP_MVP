"""Device discovery and identity helpers."""
from typing import Any
import requests

from .config import ENDPOINTS
from .rest_client import AudioCodesRESTClient


class DeviceManager:
    def __init__(self, rest: AudioCodesRESTClient) -> None:
        self.rest = rest

    def get_status(self) -> Any:
        return self.rest.get_json_or_text(ENDPOINTS["device_status"])

    def identify_device(self) -> dict:
        status = self.get_status()
        if not isinstance(status, dict):
            return {"status": "unknown", "raw_response": status}

        # Keep the raw response: exact field names can vary by API response/version.
        return {
            "status": "identified",
            "device_information": status,
        }

    def test_connection(self) -> dict:
        try:
            result = self.identify_device()
            return {"reachable": True, **result}
        except requests.RequestException as exc:
            return {"reachable": False, "error": str(exc)}
