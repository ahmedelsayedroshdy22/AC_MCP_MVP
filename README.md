# AudioCodes MCP

**Developed by Ahmed Zayed**

## About

AudioCodes MCP is a Python-based project that connects AudioCodes SBC and MediaPack devices with AI agents using the Model Context Protocol (MCP).

It allows users to manage and monitor devices through AI-powered tools and a simple desktop application.

## Key Features

- Register and manage AudioCodes devices.
- Test device connectivity.
- Retrieve device status and alarms.
- Retrieve device configuration using REST APIs.
- Execute CLI commands and scripts.
- Search the official AudioCodes CLI Reference Guide.
- Connect AI agents to AudioCodes devices through MCP.
- Manage the application through a Windows desktop GUI.

## Technologies

- Python
- PySide6
- FastMCP
- AudioCodes REST API
- AudioCodes CLI
- OpenAI-compatible SDK
- PyInstaller

## Architecture

The project consists of three main components:

1. **Desktop Application:** Provides the graphical interface for managing devices and the MCP server.
2. **MCP Server:** Exposes AudioCodes operations as tools.
3. **AI Agent:** Understands user requests and uses MCP tools to interact with devices.

## MCP Connection

The server uses Streamable HTTP.

```text
http://127.0.0.1:8000/mcp
```

## Author

**Ahmed Zayed**

---

*An independent project for AI-powered AudioCodes device management and automation. Not an official AudioCodes product.*