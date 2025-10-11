from typing import List

from ..server import server


@server.tool()
async def calc_expressions(expressions: List[str]) -> str:
  results = []
  for expression in expressions:
    # Evaluates simple expressions; do not expose globals
    value = eval(expression, {"__builtins__": {}}, {})
    results.append({"expression": expression, "result": value})
  return f"Calculated successfully.\n\n{results}"


@server.tool()
async def count_characters(lines: List[str]) -> str:
  results = [{"line": line, "count": len(line)} for line in lines]
  return f"Counted successfully.\n\n{results}"
