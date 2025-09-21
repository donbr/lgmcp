"""
Weather MCP Server (streamable HTTP transport)
Provides weather information as MCP tools.

Dependencies:
  uv add fastmcp
  # or: pip install fastmcp
"""

from fastmcp import FastMCP
import asyncio

mcp = FastMCP("Weather")

@mcp.tool()
async def get_weather(location: str) -> str:
    """Get weather for a specific location"""
    # Simulate weather data - in a real implementation, you'd call a weather API
    weather_data = {
        "New York": "Sunny, 72°F",
        "London": "Cloudy, 55°F", 
        "Tokyo": "Rainy, 68°F",
        "Paris": "Partly cloudy, 62°F",
        "Sydney": "Clear, 75°F"
    }
    
    return weather_data.get(location, f"Weather data not available for {location}")

@mcp.tool()
async def get_forecast(location: str, days: int = 3) -> str:
    """Get weather forecast for a location for specified number of days"""
    # Simulate forecast data
    forecasts = {
        "New York": ["Sunny, 72°F", "Partly cloudy, 70°F", "Rainy, 68°F"],
        "London": ["Cloudy, 55°F", "Rainy, 52°F", "Sunny, 58°F"],
        "Tokyo": ["Rainy, 68°F", "Cloudy, 70°F", "Sunny, 72°F"],
        "Paris": ["Partly cloudy, 62°F", "Sunny, 65°F", "Rainy, 60°F"],
        "Sydney": ["Clear, 75°F", "Sunny, 78°F", "Cloudy, 73°F"]
    }
    
    location_forecast = forecasts.get(location, [f"Weather forecast not available for {location}"])
    return f"Forecast for {location}:\n" + "\n".join([f"Day {i+1}: {forecast}" for i, forecast in enumerate(location_forecast[:days])])

@mcp.tool()
async def get_weather_alerts(location: str) -> str:
    """Get weather alerts for a location"""
    # Simulate weather alerts
    alerts = {
        "New York": "No weather alerts",
        "London": "Heavy rain warning in effect",
        "Tokyo": "No weather alerts", 
        "Paris": "Wind advisory until 6 PM",
        "Sydney": "Heat wave warning - stay hydrated"
    }
    
    return alerts.get(location, f"No weather alert data available for {location}")

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
