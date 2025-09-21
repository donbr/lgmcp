"""
LangGraph Workflow using MCP tools with ToolNode and OpenAI GPT-5-nano
Demonstrates how to use MCP tools in a LangGraph workflow with OpenAI's GPT-5-nano model.
"""

import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode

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

async def create_mcp_workflow():
    """Create a LangGraph workflow with MCP tools using OpenAI GPT-5-nano"""

    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY environment variable is required. "
            "Please set it with your OpenAI API key."
        )

    # Initialize the model (Note: GPT-5-nano may have known issues with empty responses)
    # view langgraph example here for information on specifying LLM at runtime:  https://langchain-ai.github.io/langgraph/how-tos/graph-api/#add-runtime-configuration
    model = init_chat_model("openai:gpt-5-nano", temperature=0)
    
    # Get absolute paths to MCP servers
    current_dir = Path(__file__).parent
    project_root = current_dir.parent.parent
    math_server_path = project_root / "mcp-servers" / "math" / "math_server.py"
    weather_server_url = "http://localhost:8000/mcp"
    
    # Set up MCP client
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
    
    # Get tools from MCP servers
    tools = await client.get_tools()
    
    # Bind tools to model
    model_with_tools = model.bind_tools(tools)
    
    # Create ToolNode
    tool_node = ToolNode(tools)
    
    def should_continue(state: MessagesState):
        """Determine whether to continue to tools or end"""
        messages = state["messages"]
        last_message = messages[-1]
        if last_message.tool_calls:
            return "tools"
        return END
    
    # Define call_model function
    async def call_model(state: MessagesState):
        """Call the model with the current state"""
        messages = state["messages"]
        response = await model_with_tools.ainvoke(messages)
        return {"messages": [response]}
    
    # Build the graph
    builder = StateGraph(MessagesState)
    builder.add_node("call_model", call_model)
    builder.add_node("tools", tool_node)
    
    builder.add_edge(START, "call_model")
    builder.add_conditional_edges(
        "call_model",
        should_continue,
    )
    builder.add_edge("tools", "call_model")
    
    # Compile the graph
    graph = builder.compile()
    
    return graph

async def main():
    """Main function to demonstrate the MCP workflow with GPT-5-nano"""
    print("Note: Using GPT-5-nano which may have integration issues including empty responses.")
    print("If you encounter empty responses, this is a known issue with GPT-5-nano in LangChain.\n")

    try:
        print("Creating MCP workflow...")
        graph = await create_mcp_workflow()

        print("\n=== Math Workflow Example ===")
        try:
            math_response = await graph.ainvoke(
                {"messages": [{"role": "user", "content": "Calculate (10 + 5) × 3 and then find 2 to the power of 10"}]}
            )
            response_content = math_response['messages'][-1].content
            if not response_content or response_content.strip() == "":
                print("Warning: GPT-5-nano returned empty content (known issue)")
            else:
                print(f"Math workflow response: {response_content}")
        except Exception as e:
            print(f"Math workflow example failed: {e}")

        print("\n=== Weather Workflow Example ===")
        try:
            weather_response = await graph.ainvoke(
                {"messages": [{"role": "user", "content": "Get the weather in Paris and check for any weather alerts in Sydney"}]}
            )
            response_content = weather_response['messages'][-1].content
            if not response_content or response_content.strip() == "":
                print("Warning: GPT-5-nano returned empty content (known issue)")
            else:
                print(f"Weather workflow response: {response_content}")
        except Exception as e:
            print(f"Weather workflow example failed: {e}")
            print("Note: Make sure the weather server is running with 'uv run python mcp-servers/weather/weather_server.py'")

        print("\n=== Complex Workflow Example ===")
        try:
            complex_response = await graph.ainvoke(
                {"messages": [{"role": "user", "content": "First calculate 25 × 4, then get the weather forecast for London for 3 days, and finally check if there are any weather alerts in Tokyo"}]}
            )
            response_content = complex_response['messages'][-1].content
            if not response_content or response_content.strip() == "":
                print("Warning: GPT-5-nano returned empty content (known issue)")
            else:
                print(f"Complex workflow response: {response_content}")
        except Exception as e:
            print(f"Complex workflow example failed: {e}")

    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Failed to create MCP workflow: {e}")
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
