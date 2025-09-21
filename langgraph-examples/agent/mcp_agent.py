"""
LangGraph Agent using MCP tools with OpenAI GPT-5-nano
Demonstrates how to use MCP tools in a LangGraph agent with OpenAI's GPT-5-nano model.
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI

# Load environment variables from .env file
load_dotenv()

# --- Load .env from repo root BEFORE importing langchain/langgraph ---
from dotenv import load_dotenv, find_dotenv
# Prefer discover from current working directory upward
dotenv_path = find_dotenv(usecwd=True)
load_dotenv(dotenv_path=dotenv_path, override=True)

# Optional: assert what we loaded (prints once; remove if noisy)
if not dotenv_path:
    print("⚠️  .env not found via find_dotenv(usecwd=True); env vars must already be set in the shell.")
else:
    print(f"✅ Loaded .env: {dotenv_path}")

async def create_mcp_agent():
    """Create a LangGraph agent with MCP tools using OpenAI GPT-5-nano"""

    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY environment variable is required. "
            "Please set it with your OpenAI API key."
        )

    # Get absolute paths to MCP servers
    current_dir = Path(__file__).parent
    project_root = current_dir.parent.parent
    math_server_path = project_root / "mcp-servers" / "math" / "math_server.py"
    weather_server_url = "http://localhost:8000/mcp"

    # Initialize MCP client with both servers
    client = MultiServerMCPClient(
        {
            "math": {
                "command": "python",
                "args": [str(math_server_path)],
                "transport": "stdio",
            },
            "weather": {
                "url": weather_server_url,
                "transport": "streamable_http",
            }
        }
    )

    # Get tools from MCP servers (no context manager needed)
    tools = await client.get_tools()

    # Create the language model (Note: GPT-5-nano may have known issues with empty responses)
    model = ChatOpenAI(
        model="gpt-5-nano",
        api_key=api_key,
        temperature=0
    )

    # Create the agent
    agent = create_react_agent(
        model,
        tools
    )

    return agent

async def main():
    """Main function to demonstrate the MCP agent with GPT-5-nano"""
    print("Note: Using GPT-5-nano which may have integration issues including empty responses.")
    print("If you encounter empty responses, this is a known issue with GPT-5-nano in LangChain.\n")
    try:
        print("Creating MCP agent...")
        agent = await create_mcp_agent()

        print("\n=== Math Example ===")
        try:
            math_response = await agent.ainvoke(
                {"messages": [{"role": "user", "content": "What's (3 + 5) × 12? Also calculate 2 to the power of 8."}]}
            )
            response_content = math_response['messages'][-1].content
            if not response_content or response_content.strip() == "":
                print("Warning: GPT-5-nano returned empty content (known issue)")
            else:
                print(f"Math response: {response_content}")
        except Exception as e:
            print(f"Math example failed: {e}")

        print("\n=== Weather Example ===")
        try:
            weather_response = await agent.ainvoke(
                {"messages": [{"role": "user", "content": "What's the weather in New York? Also get the 3-day forecast for Tokyo."}]}
            )
            response_content = weather_response['messages'][-1].content
            if not response_content or response_content.strip() == "":
                print("Warning: GPT-5-nano returned empty content (known issue)")
            else:
                print(f"Weather response: {response_content}")
        except Exception as e:
            print(f"Weather example failed: {e}")
            print("Note: Make sure the weather server is running with 'uv run python mcp-servers/weather/weather_server.py'")

        print("\n=== Combined Example ===")
        try:
            combined_response = await agent.ainvoke(
                {"messages": [{"role": "user", "content": "Calculate 15 × 4, then tell me the weather in London and any weather alerts."}]}
            )
            response_content = combined_response['messages'][-1].content
            if not response_content or response_content.strip() == "":
                print("Warning: GPT-5-nano returned empty content (known issue)")
            else:
                print(f"Combined response: {response_content}")
        except Exception as e:
            print(f"Combined example failed: {e}")

    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Failed to create MCP agent: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # Check for required environment variable
    if not os.getenv("OPENAI_API_KEY"):
        print("\nError: OPENAI_API_KEY environment variable is not set.")
        print("Please set it with: export OPENAI_API_KEY='your-api-key'")
        print("You can get an API key from: https://platform.openai.com/api-keys")
        print("Note: GPT-5-nano is a newer model that may have some integration issues.\n")
        sys.exit(1)

    asyncio.run(main())
