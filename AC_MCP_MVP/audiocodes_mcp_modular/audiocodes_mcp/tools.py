"""MCP tool definitions. This layer calls the REST/device services."""
from functools import lru_cache
import requests

from . import config
from .config import ENDPOINTS
from .rest_client import AudioCodesRESTClient
from .device_manager import DeviceManager

rest = AudioCodesRESTClient()
devices = DeviceManager(rest)


def register_tools(mcp) -> None:
    @mcp.tool()
    def get_device_status():
        """Get AudioCodes SBC status and available device identity/version details."""
        return devices.get_status()

    @mcp.tool()
    def identify_device():
        """Identify the connected AudioCodes device using its status response."""
        return devices.identify_device()

    @mcp.tool()
    def test_device_connection():
        """Test connectivity to the configured AudioCodes SBC."""
        return devices.test_connection()

    @mcp.tool()
    def get_active_alarms():
        """Retrieve active alarms from the configured AudioCodes SBC."""
        try:
            return rest.get_json_or_text(ENDPOINTS["active_alarms"])
        except requests.RequestException as exc:
            return {"error": str(exc)}

    @mcp.tool()
    def get_alarm_history():
        """Retrieve alarm history from the configured AudioCodes SBC."""
        try:
            return rest.get_json_or_text(ENDPOINTS["alarm_history"])
        except requests.RequestException as exc:
            return {"error": str(exc)}

    @lru_cache(maxsize=1)
    def _cached_ini() -> str:
        response = rest.get(
            ENDPOINTS["device_config"],
            timeout=60,
        )
        if "Object Not Found" in response.text:
            return "MEDIAPACK_UNSUPPORTED: Object Not Found"
        if not response.text.strip():
            return "EMPTY_CONFIGURATION: Device returned an empty INI."
        return response.text[:config.MAX_CONFIG_CHARS]

    @mcp.tool()
    def get_device_config(refresh: bool = False):
        """Get the complete device INI configuration. Use refresh=true to download it again."""
        try:
            if refresh:
                _cached_ini.cache_clear()
            result = _cached_ini()
            if len(result) >= config.MAX_CONFIG_CHARS:
                return (
                    f"Configuration may be truncated at {config.MAX_CONFIG_CHARS} "
                    "characters. Increase MAX_CONFIG_CHARS if appropriate.\n" + result
                )
            return result
        except requests.RequestException as exc:
            return {"error": f"INI download failed: {exc}"}

    @mcp.tool()
    def search_device_config(search_text: str, max_matches: int = 30):
        """Search the downloaded INI for a text string and return matching lines."""
        if not search_text.strip():
            return "Provide search_text."
        if not 1 <= max_matches <= 100:
            return "max_matches must be between 1 and 100."
        config_text = get_device_config()
        if not isinstance(config_text, str) or config_text.startswith(
            ("MEDIAPACK_UNSUPPORTED:", "EMPTY_CONFIGURATION:", "{'error'")
        ):
            return config_text

        matches = []
        for number, line in enumerate(config_text.splitlines(), 1):
            if search_text.casefold() in line.casefold():
                matches.append(f"{number}: {line}")
                if len(matches) >= max_matches:
                    break
        return "\n".join(matches) if matches else f"No matches for: {search_text}"
