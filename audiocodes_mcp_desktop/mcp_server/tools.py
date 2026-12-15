"""Register AudioCodes MCP tools. No device credentials are exposed as tool arguments."""
from mcp.server.fastmcp import FastMCP
from app.config_manager import load_config, get_device
from mcp_server.rest_client import request_device
from mcp_server.rest_client import request_device, upload_cli_script
import requests
def register_tools(mcp: FastMCP):
    @mcp.tool()
    def list_registered_devices() -> list[dict]:
        """List configured AudioCodes devices. Passwords are never returned."""
        config = load_config()
        return [{"id": d["id"], "name": d["name"], "base_url": d["base_url"]}
                for d in config.get("devices", [])]

    @mcp.tool()
    def test_device_connection(device_id: str) -> dict:
        """Test connectivity to a registered AudioCodes device."""
        device = get_device(load_config(), device_id)
        try:
            result = request_device(device, "GET", "/api/v1/status")
            return {"success": True, "device_id": device_id, "response": result}
        except Exception as exc:
            return {"success": False, "device_id": device_id, "error": str(exc)}

    @mcp.tool()
    def get_device_status(device_id: str) -> dict:
        """Read the status of a registered AudioCodes device."""
        return request_device(get_device(load_config(), device_id), "GET", "/api/v1/status")

    @mcp.tool()
    def get_active_alarms(device_id: str) -> dict:
        """Read active alarms from a registered AudioCodes device."""
        return request_device(get_device(load_config(), device_id), "GET", "/api/v1/alarms/active")

    @mcp.tool()
    def get_alarm_history(device_id: str) -> dict:
        """Read alarm history from a registered AudioCodes device."""
        return request_device(get_device(load_config(), device_id), "GET", "/api/v1/alarms/history")

    @mcp.tool()
    def get_device_config(device_id: str) -> dict:
        """Read the full INI configuration file from a registered AudioCodes device."""
        return request_device(get_device(load_config(), device_id), "GET", "/api/v1/files/ini")
    
    
    
    @mcp.tool()
    def upload_incremental_cli_script(device_id: str, script: str) -> dict:
        """
        Upload an incremental CLI script.
        This can immediately change device configuration.
        Obtain explicit user approval before execution.
        """

        device = get_device(load_config(), device_id)

        response = upload_cli_script(device, script)

        return {
            "device_id": device_id,
            "upload_response": response,
            "note": "Verify the upload result. Configuration is not automatically saved."
        }



    @mcp.tool()
    def save_device_configuration(device_id: str) -> dict:
        """Save the device configuration. This is a state-changing operation; obtain explicit user approval before calling."""
        device = get_device(load_config(), device_id)
        response = request_device(device, "POST", "/api/v1/actions/saveConfiguration")
        return {"device_id": device_id, "save_response": response}
