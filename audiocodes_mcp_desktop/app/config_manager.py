"""JSON configuration helpers. Secrets are deliberately not stored here."""
import json
from pathlib import Path
import os
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if getattr(sys, "frozen", False):
    APP_DATA = Path(os.environ.get("APPDATA", Path.home())) / "AudioCodesMCP"
    DEFAULT_CONFIG_PATH = APP_DATA / "config.json"
else:
    DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "config.json"
CONFIG_PATH = Path(os.environ.get("AUDIOCODES_MCP_CONFIG", DEFAULT_CONFIG_PATH))

DEFAULT_CONFIG = {
    "server": {"host": "127.0.0.1", "port": 8000, "transport": "streamable-http"},
    "security": {"authentication": True},
    "devices": []
}

def load_config():
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not CONFIG_PATH.exists():
        save_config(DEFAULT_CONFIG.copy())
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        raise RuntimeError(f"Cannot read {CONFIG_PATH}: {exc}") from exc
    merged = json.loads(json.dumps(DEFAULT_CONFIG))
    merged.update(data)
    merged["server"] = {**DEFAULT_CONFIG["server"], **data.get("server", {})}
    merged["security"] = {**DEFAULT_CONFIG["security"], **data.get("security", {})}
    merged["devices"] = data.get("devices", [])
    return merged

def save_config(config):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    temp = CONFIG_PATH.with_suffix(".tmp")
    temp.write_text(json.dumps(config, indent=2), encoding="utf-8")
    temp.replace(CONFIG_PATH)

def add_device(config, device):
    devices = config.setdefault("devices", [])
    for index, existing in enumerate(devices):
        if existing.get("id") == device["id"]:
            devices[index] = device
            return
    devices.append(device)

def remove_device(config, device_id):
    config["devices"] = [d for d in config.get("devices", []) if d.get("id") != device_id]

def get_device(config, device_id):
    for device in config.get("devices", []):
        if device.get("id") == device_id:
            return device
    raise ValueError(f"Unknown device_id: {device_id}")
