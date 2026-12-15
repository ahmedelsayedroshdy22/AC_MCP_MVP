"""Function-based AudioCodes REST helpers."""
import requests
from security.credentials import get_device_password

def request_device(device, method, path, **kwargs):
    base_url = device["base_url"].rstrip("/")
    url = f"{base_url}{path}"
    response = requests.request(
        method=method.upper(),
        url=url,
        auth=(device["username"], get_device_password(device["id"])),
        verify=bool(device.get("verify_tls", True)),
        timeout=kwargs.pop("timeout", 30),
        headers={"Accept": "application/json", **kwargs.pop("headers", {})},
        **kwargs,
    )
    response.raise_for_status()
    if not response.content:
        return {"http_status": response.status_code, "content": ""}
    try:
        return response.json()
    except ValueError:
        return {"http_status": response.status_code, "content": response.text}




def upload_cli_script(device, script):
    """Upload an incremental CLI script using multipart/form-data."""

    base_url = device["base_url"].rstrip("/")
    url = f"{base_url}/api/v1/files/cliScript/incremental"

    files = {
        "file": (
            "cli.txt",
            script.encode("utf-8"),
            "application/octet-stream"
        )
    }

    response = requests.put(
        url=url,
        auth=(
            device["username"],
            get_device_password(device["id"])
        ),
        files=files,
        verify=bool(device.get("verify_tls", True)),
        timeout=60,
        headers={"Accept": "application/json"}
    )

    response.raise_for_status()

    try:
        return response.json()
    except ValueError:
        return {
            "http_status": response.status_code,
            "content": response.text
        }
