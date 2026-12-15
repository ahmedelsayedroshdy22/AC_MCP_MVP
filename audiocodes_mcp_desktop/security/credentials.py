"""Store device passwords and the MCP bearer token in the OS credential store."""
import keyring
from keyring.errors import PasswordDeleteError

SERVICE = "AudioCodesMCP"

def set_device_password(device_id, password):
    keyring.set_password(SERVICE, f"device:{device_id}", password)

def get_device_password(device_id):
    password = keyring.get_password(SERVICE, f"device:{device_id}")
    if password is None:
        raise RuntimeError(f"No password is stored for device '{device_id}'. Re-enter it in the desktop app.")
    return password

def delete_device_password(device_id):
    try:
        keyring.delete_password(SERVICE, f"device:{device_id}")
    except (PasswordDeleteError, keyring.errors.KeyringError):
        pass

def get_or_create_mcp_token():
    import secrets
    token = keyring.get_password(SERVICE, "mcp:bearer-token")
    if not token:
        token = secrets.token_urlsafe(40)
        keyring.set_password(SERVICE, "mcp:bearer-token", token)
    return token
