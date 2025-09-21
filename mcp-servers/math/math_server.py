"""
Math MCP Server (dual transport: stdio/streamable-http)
Provides basic math operations as MCP tools.

Supports both stdio (default) and streamable-http transports for flexibility:
- stdio: For local development and IDE integration
- streamable-http: For cloud deployment and network access

Dependencies:
  uv add fastmcp
  # or: pip install fastmcp

Usage:
  # Default (stdio):
  python math_server.py

  # HTTP mode:
  python math_server.py --transport streamable-http
  python math_server.py --transport streamable-http --port 8001
"""

import argparse
import os
from fastmcp import FastMCP

mcp = FastMCP("Math")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers"""
    return a * b

@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract second number from first number"""
    return a - b

@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divide first number by second number"""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b

@mcp.tool()
def power(base: float, exponent: float) -> float:
    """Raise base to the power of exponent"""
    return base ** exponent

if __name__ == "__main__":
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="Math MCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="Transport mode (default: stdio)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8001,
        help="Port for HTTP transport (default: 8001)"
    )

    args = parser.parse_args()

    # Check for FastMCP Cloud environment
    # FastMCP Cloud sets specific environment variables we can detect
    is_cloud = os.getenv("FASTMCP_CLOUD") or os.getenv("RAILWAY_ENVIRONMENT")

    if is_cloud:
        # In cloud environment, use streamable-http
        # Port is typically provided by the platform
        port = int(os.getenv("PORT", 8000))
        mcp.run(transport="streamable-http", host="0.0.0.0", port=port)
    elif args.transport == "streamable-http":
        # Local HTTP mode with specified port
        mcp.run(transport="streamable-http", host="127.0.0.1", port=args.port)
    else:
        # Default stdio mode for local development
        mcp.run(transport="stdio")
