# Simple MCP Server

This is a simple MCP server that supports both stdio and network access. It can be used as a getting started/template for building other mcp servers.

## Installation

This project uses [uv](https://github.com/astral-sh/uv) for dependency management.

1.  Install uv:

    ```bash
    pip install uv
    ```

2.  Create a virtual environment:

    ```bash
    uv venv
    ```

3.  Install dependencies:

    ```bash
    uv pip install -r requirements.txt
    ```

## Usage

This server can be run in two modes: stdio or network.

### Stdio Mode

In stdio mode, the server communicates over standard input and standard output.

```bash
python main.py --stdio
```

To interact with the server, you can type MCP commands directly into the console. For example, to get a greeting:

```json
{
  "id": "1",
  "prompt": "greet"
}
```

The server will respond with:

```json
{
  "id": "1",
  "reply": "Hello, MCP!"
}
```

### Network Mode

In network mode, the server listens for TCP connections on a specified host and port.

```bash
python main.py --host 127.0.0.1 --port 8888
```

You can connect to the server using a tool like `netcat`:

```bash
nc 127.0.0.1 8888
```

Then, you can send MCP commands just like in stdio mode.
