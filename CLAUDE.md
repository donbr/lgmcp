# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview
This is a LangGraph + MCP (Model Context Protocol) integration project that demonstrates using MCP servers as tools within LangGraph agents and workflows. The project uses OpenAI GPT-5-nano and shows two transport types: stdio (math server) and HTTP (weather server).

## Key Commands

### Environment Setup
```bash
# Install all dependencies from pyproject.toml
uv sync

# Copy environment template and configure API keys
cp .env.example .env
# Edit .env with your OPENAI_API_KEY and optional LangSmith keys
```

### Run Examples
```bash
# Start weather server (required for examples) - runs on port 8000
uv run python mcp-servers/weather/weather_server.py

# In another terminal, run examples directly:
uv run python langgraph-examples/agent/mcp_agent.py      # LangGraph agent with MCP tools
uv run python langgraph-examples/workflow/mcp_workflow.py # LangGraph workflow with MCP tools
```

### Run Individual MCP Servers
```bash
# Math server (stdio - default mode for local development)
uv run python mcp-servers/math/math_server.py

# Math server (HTTP mode on port 8001 - for testing cloud behavior)
uv run python mcp-servers/math/math_server.py --transport streamable-http --port 8001

# Weather server (HTTP on port 8000)
uv run python mcp-servers/weather/weather_server.py
```

## Architecture

The codebase demonstrates MCP-LangGraph integration through a layered architecture:

1. **MCP Server Layer** (`mcp-servers/`):
   - Math server: Dual transport support - stdio (default) for local dev, streamable-http for cloud deployment
   - Weather server (HTTP transport): Uses FastMCP with streamable-http at `http://localhost:8000/mcp`
   - Both servers include dependency headers and use modern `from fastmcp import FastMCP`
   - Cloud-optimized versions available for FastMCP Cloud deployment

2. **LangGraph Integration Layer** (`langgraph-examples/`):
   - Agent pattern (`agent/mcp_agent.py`): Uses `create_react_agent` with MCP tools via `MultiServerMCPClient`
   - Workflow pattern (`workflow/mcp_workflow.py`): Uses `StateGraph` with `ToolNode` for structured tool orchestration
   - Both use OpenAI GPT-5-nano with proper environment variable loading

3. **Environment Configuration**:
   - Uses `python-dotenv` for `.env` file loading
   - Environment variable precedence: System env vars > .env file > defaults
   - Required: `OPENAI_API_KEY`
   - Optional: `LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`

## Key Implementation Patterns

### MCP Client Initialization
Both examples use `MultiServerMCPClient` from `langchain_mcp_adapters.client` to connect multiple MCP servers:
- Math server: stdio transport with Python subprocess (default for local development)
- Weather server: streamable_http transport to localhost:8000
- No context manager needed for MCP client (as of langchain-mcp-adapters 0.1.0)
- Math server supports HTTP mode on port 8001 for cloud deployment testing

### Model Configuration
- Uses `ChatOpenAI` with `gpt-5-nano` model instead of Anthropic
- Agent: Direct model instantiation with API key validation
- Workflow: Uses `init_chat_model("openai:gpt-5-nano")` pattern

### Environment Variable Loading
- All Python files use `load_dotenv()` at startup
- Explicit API key validation with helpful error messages
- System environment variables take precedence over .env file values

### Path Resolution
All scripts use `Path(__file__).parent` navigation to ensure correct relative paths regardless of execution location.

## FastMCP Server Architecture

MCP servers follow FastMCP patterns:
- Include dependency headers: `# uv add fastmcp`
- Use modern import: `from fastmcp import FastMCP`
- Self-contained with installation instructions
- No separate requirements.txt files (consolidated in pyproject.toml)

## Development Notes

When adding new MCP servers:
1. Create server directory under `mcp-servers/`
2. Include dependency header and use `from fastmcp import FastMCP`
3. Add dependencies to main `pyproject.toml`, not separate requirements.txt
4. Update examples in `langgraph-examples/` to demonstrate usage
5. Update `config/mcp_config.json` with server configuration

The weather server must be running on port 8000 before executing agent or workflow examples.

## Known Issues
- GPT-5-nano may return empty responses (documented limitation in examples)
- Weather server must be started before running examples that use weather tools
- Math operations use int/float types - ensure proper type handling in tool calls

## Cloud Deployment

### FastMCP Cloud
Both MCP servers are ready for deployment to FastMCP Cloud:

1. **Math Server Entrypoints**:
   - `mcp-servers/math/math_server.py` - Auto-detects cloud environment via env vars
   - `mcp-servers/math/math_server_cloud.py` - Dedicated cloud version (HTTP-only)

2. **Weather Server Entrypoint**:
   - `mcp-servers/weather/weather_server.py` - Already configured for cloud

The math server automatically detects cloud environments (FASTMCP_CLOUD or RAILWAY_ENVIRONMENT) and switches to HTTP transport with the platform-provided PORT.

### Local Testing of Cloud Mode
```bash
# Test math server in HTTP mode locally
uv run python mcp-servers/math/math_server.py --transport streamable-http --port 8001

# Weather server already runs in HTTP mode
uv run python mcp-servers/weather/weather_server.py
```

## MCP Configuration for IDEs

This project's MCP servers can be configured for use with Claude Desktop and Cursor IDE.

### Available MCP Servers
- **Math Server** (`mcp-servers/math/math_server.py`): Basic arithmetic operations (stdio transport)
  - Tools: `add`, `multiply`, `subtract`, `divide`, `power`
- **Weather Server** (`mcp-servers/weather/weather_server.py`): Simulated weather data (streamable-http transport)
  - Tools: `get_weather`, `get_forecast`, `get_weather_alerts`

### Configuration Files
Ready-to-use MCP configuration files:

**Claude Desktop:**
- `config/claude_desktop_config_uv.json`: Production-ready setup using uv

**Cursor IDE:**
- `.cursor/mcp.json`: Project-level configuration (already active)
- `config/cursor_global_mcp.json`: Global user configuration template

### Quick Setup

**For Cursor (Recommended):**
1. The project already includes `.cursor/mcp.json` for immediate use
2. Run `uv sync` to install dependencies
3. Restart Cursor to detect the MCP servers

**For Claude Desktop:**
1. Copy `config/claude_desktop_config_uv.json` to your Claude Desktop config location:
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
   - **Linux**: `~/.config/claude/claude_desktop_config.json`
2. Run `uv sync` to install dependencies
3. Restart Claude Desktop

### Detailed Setup Guide
See `docs/MCP_SETUP_GUIDE.md` for comprehensive configuration instructions and troubleshooting.

## Dependency Management
This project uses `uv` for Python dependency management with a single `pyproject.toml` at the root. Key dependencies:
- `fastmcp`: Modern MCP server framework (replaces legacy `mcp`)
- `langchain-openai`: OpenAI integration for GPT-5-nano
- `python-dotenv`: Environment variable management
- All MCP and LangGraph dependencies consolidated in one file

Always use `uv sync` to install dependencies. The `uv.lock` file ensures reproducible builds.