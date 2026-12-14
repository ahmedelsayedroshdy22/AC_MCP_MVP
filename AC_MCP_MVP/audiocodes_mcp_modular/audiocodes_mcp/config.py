"""Central configuration and endpoint registry."""
import os
from dotenv import load_dotenv

load_dotenv()

DEVICE_BASE_URL = os.getenv("DEVICE_BASE_URL", "http://192.168.1.28").rstrip("/")
DEVICE_USERNAME = os.getenv("DEVICE_USERNAME", "Admin")
DEVICE_PASSWORD = os.getenv("DEVICE_PASSWORD", "Admin")
VERIFY_TLS = os.getenv("VERIFY_TLS", "false").lower() == "true"
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))
MAX_CONFIG_CHARS = int(os.getenv("MAX_CONFIG_CHARS", "200000"))

# Verify every path against the API documentation for the target firmware.
ENDPOINTS = {
    "api_root": "/api/v1",
    "device_status": "/api/v1/status",
    "active_alarms": "/api/v1/alarms/active",
    "alarm_history": "/api/v1/alarms/history",
    "device_config": "/api/v1/files/ini",
}
