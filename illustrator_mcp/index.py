from .server import server  # re-export

# Import features to register tools
from .features import document  # noqa: F401
from .features import image  # noqa: F401
from .features import item  # noqa: F401
from .features import path  # noqa: F401
from .features import text  # noqa: F401
from .features import utils  # noqa: F401


def main() -> None:
  try:
    # Try to use MCP Python SDK if available
    from mcp.transport.stdio import StdioServerTransport  # type: ignore
    transport = StdioServerTransport()
    server.connect(transport)  # type: ignore[attr-defined]
    print("MCP Server launched")
  except Exception:
    # Fallback to simple message so the script can run
    print("MCP SDK not available; tools registered, server not started.")


if __name__ == "__main__":
  main()
