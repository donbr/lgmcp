# LangChain MCP with LangGraph Example

This project demonstrates how to use Model Context Protocol (MCP) servers with LangGraph agents and workflows. The project is organized to clearly separate MCP servers from LangGraph code.

## Directory Structure

```
lgmcp/
├── mcp-servers/              # MCP server implementations
│   ├── math/                 # Math operations server
│   │   └── math_server.py    # Math MCP server (stdio transport)
│   └── weather/              # Weather information server
│       └── weather_server.py # Weather MCP server (HTTP transport)
├── langgraph-examples/       # LangGraph implementations
│   ├── agent/                # Agent examples
│   │   └── mcp_agent.py      # LangGraph agent with MCP tools
│   └── workflow/             # Workflow examples
│       └── mcp_workflow.py   # LangGraph workflow with MCP tools
├── config/                   # Configuration files
│   └── mcp_config.json       # MCP server configuration
├── .env.example              # Environment variables template
├── pyproject.toml            # Project dependencies and configuration
└── README.md                 # This file
```

## Features

### MCP Servers

**Math Server** (`mcp-servers/math/`)
- Provides basic math operations: add, multiply, subtract, divide, power
- Uses stdio transport for direct communication
- Lightweight and fast for mathematical computations

**Weather Server** (`mcp-servers/weather/`)
- Provides weather information and forecasts
- Uses HTTP transport for web-based communication
- Simulates weather data for demonstration purposes

### LangGraph Examples

**Agent Example** (`langgraph-examples/agent/`)
- Demonstrates using MCP tools in a LangGraph agent
- Shows how to combine multiple MCP servers
- Includes examples of math and weather tool usage

**Workflow Example** (`langgraph-examples/workflow/`)
- Demonstrates using MCP tools in a LangGraph workflow
- Shows more complex tool orchestration
- Includes conditional logic for tool selection

## Quick Start

### 1. Install Dependencies

```bash
# Install all dependencies using uv (single command for entire project)
uv sync
```

### 2. Configure Environment Variables

Copy the environment template and add your API keys:

```bash
cp .env.example .env
# Edit .env with your actual API keys
```

**Required Variables:**
- `OPENAI_API_KEY` - OpenAI API key for GPT-5-nano model

**Optional Variables (for tracing):**
- `LANGSMITH_TRACING=true` - Enable LangSmith tracing
- `LANGSMITH_API_KEY` - LangSmith API key
- `LANGSMITH_PROJECT=LangGraph-MCP-Demo` - Project name for traces

**Enhanced Environment Loading:**
The LangGraph examples use enhanced environment loading with `find_dotenv(usecwd=True)` which:
- Searches for `.env` files starting from the current working directory upward
- Automatically discovers `.env` files in parent directories
- Provides better path resolution when running from different locations

### 3. Start the Weather Server

In one terminal:
```bash
uv run python mcp-servers/weather/weather_server.py
```

### 4. Run Examples

In another terminal:

**Run the Agent Example:**
```bash
uv run python langgraph-examples/agent/mcp_agent.py
```

**Run the Workflow Example:**
```bash
uv run python langgraph-examples/workflow/mcp_workflow.py
```

## Manual Usage

### Start MCP Servers

**Option 1: Direct Python (Recommended)**

**Math Server (stdio):**
```bash
uv run python mcp-servers/math/math_server.py
```

**Weather Server (HTTP):**
```bash
uv run python mcp-servers/weather/weather_server.py
```

**Option 2: FastMCP CLI (Advanced)**

**Math Server for Development:**
```bash
# Uses FastMCP dev mode with MCP Inspector
fastmcp dev mcp-servers/math/math_server.py
```

**Weather Server for Development:**
```bash
# Uses FastMCP dev mode with MCP Inspector
fastmcp dev mcp-servers/weather/weather_server.py
```

**Weather Server with HTTP Transport:**
```bash
# Explicitly start with HTTP transport
fastmcp run mcp-servers/weather/weather_server.py --transport streamable-http --port 8000
```

### Run LangGraph Examples

**Agent:**
```bash
uv run python langgraph-examples/agent/mcp_agent.py
```

**Workflow:**
```bash
uv run python langgraph-examples/workflow/mcp_workflow.py
```

## Testing and Validation

### Test MCP Servers

**Verify Math Server (stdio):**
```bash
# Should display server startup info and wait for input
uv run python mcp-servers/math/math_server.py
```

Expected output:
```
╭────────────────────────────────────────────────────────────────────────────╮
│                                FastMCP  2.0                                │
│                 🖥️  Server name:     Math                                   │
│                 📦 Transport:       STDIO                                  │
╰────────────────────────────────────────────────────────────────────────────╯
```

**Verify Weather Server (HTTP):**
```bash
# Should start HTTP server on port 8000
uv run python mcp-servers/weather/weather_server.py
```

Expected output:
```
╭────────────────────────────────────────────────────────────────────────────╮
│                                FastMCP  2.0                                │
│               🖥️  Server name:     Weather                                  │
│               📦 Transport:       Streamable-HTTP                          │
│               🔗 Server URL:      http://127.0.0.1:8000/mcp                │
╰────────────────────────────────────────────────────────────────────────────╯
```

**Test Server Dependencies:**
```bash
# Verify all dependencies are properly installed
uv run python -c "from fastmcp import FastMCP; print('✅ FastMCP imported successfully')"
uv run python -c "from langchain_mcp_adapters.client import MultiServerMCPClient; print('✅ MCP adapters imported successfully')"
```

**Test LangGraph Examples:**
```bash
# Test imports work correctly
uv run python -c "
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
print('✅ All critical imports work correctly')
"
```

**Run Test Suite (if available):**
```bash
# Run any available tests
uv run pytest  # If tests directory exists
```

## Configuration

### MCP Server Configuration

Individual MCP servers are configured via:

- **Math Server**: Dual transport support - stdio (default) or HTTP on port 8001
- **Weather Server**: HTTP transport on port 8000
- **IDE Integration**: Use configuration files in `.cursor/mcp.json` (Cursor) or Claude Desktop settings

### Cloud Deployment

#### FastMCP Cloud

For deployment to [FastMCP Cloud](https://fastmcp.cloud):

1. **Math Server Entrypoints**:
   - `mcp-servers/math/math_server.py` - Auto-detects cloud environment
   - `mcp-servers/math/math_server_cloud.py` - Dedicated cloud version (HTTP-only)

2. **Weather Server Entrypoint**:
   - `mcp-servers/weather/weather_server.py` - Already cloud-ready

Both servers will auto-deploy when you push to GitHub if connected to FastMCP Cloud.

#### Local HTTP Mode

To run servers locally in HTTP mode (for testing cloud behavior):

```bash
# Math server on port 8001
uv run python mcp-servers/math/math_server.py --transport streamable-http --port 8001

# Weather server on port 8000 (default)
uv run python mcp-servers/weather/weather_server.py
```

### FastMCP Headers

Both MCP servers include dependency headers in their source files:
```python
# Dependencies:
#   uv add fastmcp
```

This self-documents the required dependencies for each server.

## Architecture

This example demonstrates:

1. **Separation of Concerns**: MCP servers are completely separate from LangGraph code
2. **Multiple Transport Types**: stdio for local development, HTTP for cloud deployment
3. **Dual Transport Support**: Math server supports both stdio and HTTP modes
4. **Tool Composition**: Combining tools from multiple MCP servers
5. **Flexible Integration**: Both agent and workflow patterns are supported

## Dependencies

- `fastmcp>=2.12.0`: Modern MCP server framework
- `langchain-mcp-adapters>=0.1.10`: LangChain integration for MCP
- `langgraph>=0.6.0`: LangGraph framework for building agent workflows
- `langchain>=0.3.0`: Core LangChain framework
- `langchain-openai>=0.3.33`: OpenAI model integration (GPT-5-nano)
- `python-dotenv>=1.1.1`: Environment variable management
