import argparse
from mcp.server.fastmcp import FastMCP

# Parse arguments first to configure the server
parser = argparse.ArgumentParser(
    description="A simple MCP server supporting stdio and network access."
)
parser.add_argument(
    "--stdio",
    action="store_true",
    help="Use stdio for communication instead of a TCP server.",
)
parser.add_argument(
    "--host", default="127.0.0.1", help="The host to bind the TCP server to."
)
parser.add_argument(
    "--port", type=int, default=8888, help="The port for the TCP server."
)

args = parser.parse_args()

# Create an MCP server with host/port configuration
app = FastMCP("simplemcp", host=args.host, port=args.port)

# Resources: Use @app.resource() to expose data or content that can be read by clients.
# Resources are identified by URI and represent information the client can access.
# Use cases:
# - Exposing file contents, database records, or API responses
# - Providing static or dynamic data that clients need to read
# - Making structured information available for LLM context
@app.resource("simplemcp://hello")
def get_greeting() -> str:
    """Get a personalized greeting"""
    return "Hello, MCP!"

# Prompts: Use @app.prompt() to define reusable prompt templates for LLMs.
# Prompts help structure how an LLM should approach a task with specific instructions.
# Use cases:
# - Creating standardized prompt templates for common tasks
# - Providing parameterized instructions that adapt based on input
# - Defining consistent interaction patterns for LLM conversations
@app.prompt()
def greet_user(name: str, style: str = "friendly") -> str:
    """Generate a greeting prompt"""
    styles = {
        "friendly": "Please write a warm, friendly greeting",
        "formal": "Please write a formal, professional greeting",
        "casual": "Please write a casual, relaxed greeting",
    }
    return f"{styles.get(style, styles['friendly'])} for someone named {name}."

# Tools: Use @app.tool() to expose callable functions that perform actions or computations.
# Tools allow LLMs to execute operations and receive structured results.
# Use cases:
# - Performing calculations or data transformations
# - Executing actions like file operations, API calls, or database queries
# - Providing capabilities that extend what the LLM can do
@app.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

if __name__ == "__main__":
    if args.stdio:
        print("Starting MCP server on stdio...")
        app.run()
    else:
        print(f"Starting MCP server on {args.host}:{args.port}...")
        app.run(transport="streamable-http")