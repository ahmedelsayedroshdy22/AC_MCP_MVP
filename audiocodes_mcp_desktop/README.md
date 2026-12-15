# AudioCodes MCP Desktop (starter MVP)

A Windows desktop shell for a local AudioCodes MCP server. The customer configures devices in the GUI; the MCP server listens locally over Streamable HTTP.

## What is included

- PySide6 desktop GUI: server settings, device registration, and logs.
- JSON configuration file for non-secret settings.
- Windows Credential Manager via `keyring` for device passwords and the MCP bearer token.
- Streamable HTTP MCP server, default endpoint `http://127.0.0.1:8000/mcp`.
- Starter tools for device inventory, status, alarms, INI configuration, incremental CLI upload, and save configuration.
- No embedded AI agent and no custom Python classes in the application logic.

## Important limitations

This is an MVP starter, not a certified production release. It has not been tested against your physical AudioCodes firmware or a live MCP client in this environment. Validate endpoint methods, request payload formats, response handling, and authentication with a lab SBC before deployment.

The upload and save tools are separate. The calling AI client must obtain user approval before invoking configuration-changing tools. MCP itself does not guarantee a universal approval prompt. The save tool is deliberately separate; do not call it until the upload result has been checked and the user has approved saving.

The current CLI upload endpoint uses plain text POST as a starter assumption. Confirm the exact AudioCodes REST API request format for your firmware before using it. The app does not yet implement CLI guide retrieval/search or a complete CLI safety classifier.

## Run from source on Windows

1. Install Python 3.11 or newer.
2. Open PowerShell in this project folder.
3. Create a virtual environment and install requirements:

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Start the desktop app:

   ```powershell
   python -m app.main
   ```

5. Add a device in the Devices tab. Passwords are stored in Windows Credential Manager, not `config/config.json`.
6. In the MCP Server tab, keep `127.0.0.1` and port `8000`, then click **Start MCP Server**.

## Connect MCP Inspector

Run this in a separate terminal:

```powershell
npx @modelcontextprotocol/inspector
```

Choose Streamable HTTP and enter:

`http://127.0.0.1:8000/mcp`

If authentication is enabled, retrieve the generated token from Windows Credential Manager. The desktop app displays the token in the MCP Server tab; use Show token or Copy token. Treat it as a password.

Add this HTTP header in Inspector:

`Authorization: Bearer YOUR_TOKEN`

Inspector runs its own local web UI on a different port; the MCP server remains on port 8000.

## Build the Windows application

Build on Windows (PyInstaller does not cross-compile Windows executables from Linux/macOS):

```powershell
python -m pip install -r requirements.txt
pyinstaller AudioCodesMCP.spec
```

The application is created under `dist/AudioCodesMCP/`. Test the packaged build on a clean Windows machine. The customer can launch `AudioCodesMCP.exe`; no `.bat` file is required.

## Configuration

`config/config.json` contains host, port, transport, authentication toggle, and device metadata. Passwords and bearer token are stored in Windows Credential Manager. In the packaged app, the JSON configuration is stored under the current user's AppData folder.

Default host is `127.0.0.1` for local-only access. Do not change it to `0.0.0.0` unless you have designed and tested a secure remote-access deployment, TLS termination, host allowlists, and network controls.

## Suggested next production-hardening work

- Confirm AudioCodes API method/body formats against the exact firmware version.
- Add a read-only CLI knowledge search over the supplied CLI reference guide.
- Add a robust CLI read/change classifier and explicit approval workflow.
- Add device connection diagnostics and per-device timeouts/retries.
- Add installer/signing, upgrade strategy, and a Windows service/background mode if needed.
- Add OAuth 2.1 or a documented secure remote-access design if cloud clients must connect.
