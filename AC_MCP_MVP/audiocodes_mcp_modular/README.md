# AudioCodes SBC MCP — Modular MVP

## Project structure

- `server.py`: MCP server entry point only.
- `audiocodes_mcp/config.py`: environment settings and centralized REST endpoint registry.
- `audiocodes_mcp/rest_client.py`: authenticated HTTP client.
- `audiocodes_mcp/device_manager.py`: device identity and connectivity.
- `audiocodes_mcp/cli_client.py`: reserved CLI integration boundary; intentionally disabled in this MVP.
- `audiocodes_mcp/tools.py`: MCP tools exposed to the AI.

## Install (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`, then test connectivity:

```powershell
python -c "from audiocodes_mcp.rest_client import AudioCodesRESTClient; from audiocodes_mcp.config import ENDPOINTS; print(AudioCodesRESTClient().get(ENDPOINTS['device_status']).status_code)"
```

Run the server with Streamable HTTP:

```powershell
python server.py
```

The MCP endpoint is `http://127.0.0.1:8000/mcp` by default. Configure `MCP_HOST` and `MCP_PORT` in `.env` if needed. Keep the host as `127.0.0.1` for local testing. Do not bind to `0.0.0.0` or expose this server to a network until authentication, authorization, and audit logging are implemented.

## Important

The endpoint registry contains the initial paths used by this MVP. Validate each path and response against your exact AudioCodes firmware and API documentation. The alarm-history path is especially important to verify before relying on it.

This version exposes read-only REST tools. It does not execute CLI or change configuration. We will add those only after validating CLI access and implementing command allowlists, parameter validation, approvals, and audit logging.

Do not expose complete INI contents to an external model without considering secrets in the file. Prefer HTTPS and certificate validation; Basic Auth over HTTP is not encrypted.
