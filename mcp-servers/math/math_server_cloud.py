"""
Math MCP Server - Cloud Deployment Version
Simplified HTTP-only version optimized for FastMCP Cloud.

This file is specifically for cloud deployment platforms like FastMCP Cloud.
For local development, use math_server.py instead.

Dependencies:
  uv add fastmcp
  # or: pip install fastmcp

FastMCP Cloud Entrypoint: mcp-servers/math/math_server_cloud.py
"""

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
    # Get port from environment (cloud platforms typically set this)
    port = int(os.getenv("PORT", 8000))

    # Run with streamable-http transport
    # host="0.0.0.0" allows connections from any network interface
    mcp.run(transport="streamable-http", host="0.0.0.0", port=port)