from typing import Dict, List, Callable, Any
from mcp import types

# Import tool modules here
from . import add_text, update_text, remove_text, get_document_text, indesign_status, place_object, move_object, read_layout

_MODULES = [
    add_text,
    update_text,
    remove_text,
    get_document_text,
    indesign_status,
    place_object,
    move_object,
]

def list_tools() -> List[types.Tool]:
    tools = [m.get_tool() for m in _MODULES]
    # read_layoutは複数のツールを持つので特別に処理
    tools.extend(read_layout.get_tools())
    return tools

# name -> async run(arguments) -> List[types.TextContent]
RUNNERS: Dict[str, Callable[[Dict[str, Any]], Any]] = {m.get_tool().name: m.run for m in _MODULES}

# read_layoutの各ツールのランナーを追加
RUNNERS["read_document_info"] = read_layout.run_read_document_info
RUNNERS["read_pages_info"] = read_layout.run_read_pages_info
RUNNERS["read_text_frames"] = read_layout.run_read_text_frames
RUNNERS["read_graphic_frames"] = read_layout.run_read_graphic_frames


