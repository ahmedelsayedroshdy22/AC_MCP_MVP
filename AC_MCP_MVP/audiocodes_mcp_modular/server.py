"""AudioCodes SBC MCP server using Streamable HTTP transport."""
import os

from dotenv import load_dotenv
from fastmcp import FastMCP

from audiocodes_mcp.tools import register_tools

load_dotenv()

mcp = FastMCP("AudioCodes SBC MCP By: Ahmed Zayed")
register_tools(mcp)

if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host=os.getenv("MCP_HOST", "127.0.0.1"),
        port=int(os.getenv("MCP_PORT", "8000")),
    )
