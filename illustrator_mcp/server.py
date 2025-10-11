try:
  from mcp.server import Server
except Exception:  # Graceful fallback if SDK not present during static analysis
  class Server:  # type: ignore
    def __init__(self, *args, **kwargs):
      pass
    def tool(self, *args, **kwargs):
      def deco(fn):
        return fn
      return deco

server = Server(
  name="illustrator-mcp",
  version="1.0.0",
  description="Performs operations on Illustrator documents.",
)
