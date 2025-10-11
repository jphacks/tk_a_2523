import asyncio
from typing import Any

import illustrator_mcp.features.text as text_mod


class DummyPatch:
  def __init__(self, target: Any, attr: str, value: Any) -> None:
    self.target = target
    self.attr = attr
    self.value = value
    self.original = getattr(target, attr)
  def __enter__(self):
    setattr(self.target, self.attr, self.value)
  def __exit__(self, exc_type, exc, tb):
    setattr(self.target, self.attr, self.original)


def test_list_textframes_returns_text():
  async def run() -> None:
    from illustrator_mcp.extend_utils import utils as utils_mod

    def fake_execute(_: str) -> str:
      return "[]"

    with DummyPatch(utils_mod, "execute_extend_script", fake_execute):
      result = await text_mod.list_textframes()
      assert "Retrieved successfully" in result["content"][0]["text"]
      assert "[]" in result["content"][0]["text"]

  asyncio.run(run())
