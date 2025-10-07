import argparse
import asyncio
from pydantic import AnyUrl
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamablehttp_client
from mcp.shared.context import RequestContext


async def interact_with_session(session: ClientSession):
    """
    Demonstrates how to interact with an MCP server through a ClientSession.

    This function shows the typical workflow for MCP client interactions:
    1. Initialize the connection
    2. Discover available capabilities (prompts, resources, tools)
    3. Interact with those capabilities
    """

    # Initialize the connection - must be called before any other operations
    await session.initialize()

    # List available prompts - prompts are reusable instruction templates for LLMs
    prompts = await session.list_prompts()
    print(f"Available prompts: {[p.name for p in prompts.prompts]}")

    # Get a prompt with arguments - prompts can be parameterized for different use cases
    if prompts.prompts:
        prompt = await session.get_prompt(
            "greet_user", arguments={"name": "Alice", "style": "friendly"}
        )
        print(f"Prompt result: {prompt.messages[0].content}")

    # List available resources - resources expose readable data or content
    resources = await session.list_resources()
    print(f"Available resources: {[r.uri for r in resources.resources]}")

    # List available tools - tools are callable functions that perform actions
    tools = await session.list_tools()
    print(f"Available tools: {[t.name for t in tools.tools]}")

    # Read a resource by URI - resources are accessed via their unique URI
    resource_content = await session.read_resource(AnyUrl("simplemcp://hello"))
    content_block = resource_content.contents[0]
    if isinstance(content_block, types.TextContent):
        print(f"Resource content: {content_block.text}")

    # Call a tool with arguments - tools execute and return results
    # Results come in two forms: unstructured (content) and structured (structuredContent)
    result = await session.call_tool("add", arguments={"a": 5, "b": 3})
    result_unstructured = result.content[0]
    if isinstance(result_unstructured, types.TextContent):
        print(f"Tool result: {result_unstructured.text}")
    result_structured = result.structuredContent
    print(f"Structured tool result: {result_structured}")


# Sampling callback: Optional handler for when the MCP server requests LLM completions.
# Some MCP servers may ask the client to generate text using an LLM (sampling).
# This callback allows the client to handle those requests by providing a mock or real LLM response.
async def handle_sampling_message(
    context: RequestContext[ClientSession, None],
    params: types.CreateMessageRequestParams,
) -> types.CreateMessageResult:
    """
    Handle sampling requests from the MCP server.

    In production, this would typically call a real LLM API (OpenAI, Anthropic, etc.)
    This example returns a mock response for demonstration purposes.
    """
    print(f"Sampling request: {params.messages}")
    return types.CreateMessageResult(
        role="assistant",
        content=types.TextContent(
            type="text",
            text="Hello, world! from model",
        ),
        model="gpt-3.5-turbo",
        stopReason="endTurn",
    )


async def main():
    """
    Main entry point for the MCP client.

    Supports two transport modes:
    - stdio: Launches the server as a subprocess and communicates via stdin/stdout
    - HTTP: Connects to a running server via HTTP at the specified host:port
    """
    parser = argparse.ArgumentParser(description="A simple MCP client.")
    parser.add_argument(
        "--stdio",
        action="store_true",
        help="Use stdio for communication.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="The host to connect to.")
    parser.add_argument(
        "--port", type=int, default=8888, help="The port to connect to."
    )
    args = parser.parse_args()

    if args.stdio:
        # stdio mode: Launch the server as a subprocess
        # This is useful for local development and when packaging the server with the client
        server_params = StdioServerParameters(
            command="python",
            args=["main.py", "--stdio"],
        )
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(
                read, write, sampling_callback=handle_sampling_message
            ) as session:
                await interact_with_session(session)
    else:
        # HTTP mode: Connect to a running server over the network
        # The server must be started separately with: python main.py --host <host> --port <port>
        url = f"http://{args.host}:{args.port}/mcp"
        async with streamablehttp_client(url) as (read, write, _):
            async with ClientSession(
                read, write, sampling_callback=handle_sampling_message
            ) as session:
                await interact_with_session(session)


if __name__ == "__main__":
    asyncio.run(main())
