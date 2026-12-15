"""AudioCodes MCP Streamable HTTP server."""
import hmac
import logging

from mcp.server.fastmcp import FastMCP
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import uvicorn

from app.config_manager import load_config
from security.credentials import get_or_create_mcp_token
from mcp_server.tools import register_tools

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("audiocodes-mcp")


async def auth_dispatch(request, call_next):
    """Protect the MCP endpoint with the locally stored bearer token."""
    if request.url.path.rstrip("/") == "/mcp":
        supplied = request.headers.get("authorization", "")
        expected_token = request.app.state.audiocodes_mcp_token
        expected = f"Bearer {expected_token}"
        if not hmac.compare_digest(supplied, expected):
            return JSONResponse({"error": "Unauthorized"}, status_code=401)
    return await call_next(request)


def run_server():
    config = load_config()
    server_config = config["server"]
    auth_enabled = bool(config.get("security", {}).get("authentication", True))

    mcp = FastMCP("AudioCodes MCP")
    register_tools(mcp)
    app = mcp.streamable_http_app()

    if auth_enabled:
        # Starlette's middleware is registered with add_middleware().
        # Starlette does not provide the FastAPI-style @app.middleware decorator.
        app.state.audiocodes_mcp_token = get_or_create_mcp_token()
        app.add_middleware(BaseHTTPMiddleware, dispatch=auth_dispatch)

    host = server_config.get("host", "127.0.0.1")
    port = int(server_config.get("port", 8000))

    logger.info("Starting AudioCodes MCP at http://%s:%s/mcp", host, port)
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    run_server()
