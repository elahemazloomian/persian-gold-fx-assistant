"""Our own MCP server (stdio). Two read-only tools: get_quote and calculate."""
from mcp.server.mcpserver import MCPServer

from src.tools.calculator import CalcError, calculate as run_calculation
from src.tools.quote import get_quote as run_quote

server = MCPServer("gold-fx-tools")


@server.tool()
def get_quote(asset: str, mode: str = "auto") -> dict:
    """Current rate of price_dollar_rl, price_eur or geram18 with source and time."""
    return run_quote(asset, mode)


@server.tool()
def calculate(operation: str, inputs: dict) -> dict:
    """Deterministic calculation in Toman: invoice, vat, convert or metal_value."""
    try:
        return run_calculation(operation, **inputs)
    except (CalcError, TypeError) as error:
        return {"status": "invalid_request", "message": str(error)}


if __name__ == "__main__":
    server.run()
