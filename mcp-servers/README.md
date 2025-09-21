# MCP Servers

This directory contains the Model Context Protocol (MCP) server implementations.

## Math Server

**Location**: `math/math_server.py`
**Transport**: stdio
**Purpose**: Provides basic mathematical operations

### Tools Available:
- `add(a: int, b: int) -> int`: Add two numbers
- `multiply(a: int, b: int) -> int`: Multiply two numbers  
- `subtract(a: int, b: int) -> int`: Subtract second number from first
- `divide(a: float, b: float) -> float`: Divide first number by second
- `power(base: float, exponent: float) -> float`: Raise base to the power of exponent

### Usage:
```bash
python math/math_server.py
```

## Weather Server

**Location**: `weather/weather_server.py`
**Transport**: streamable-http
**Purpose**: Provides weather information and forecasts

### Tools Available:
- `get_weather(location: str) -> str`: Get current weather for a location
- `get_forecast(location: str, days: int = 3) -> str`: Get weather forecast for specified days
- `get_weather_alerts(location: str) -> str`: Get weather alerts for a location

### Usage:
```bash
python weather/weather_server.py
```

The weather server will be available at `http://localhost:8000/mcp`

## Dependencies

Each server has its own `requirements.txt` file with the necessary dependencies:

- **Math server**: Only requires `mcp`
- **Weather server**: Requires `mcp`, `fastapi`, and `uvicorn`

## Adding New Servers

To add a new MCP server:

1. Create a new directory under `mcp-servers/`
2. Implement your server using the `mcp` library
3. Add a `requirements.txt` file
4. Update the configuration in `../config/mcp_config.json`
5. Update the LangGraph examples to include your new server
