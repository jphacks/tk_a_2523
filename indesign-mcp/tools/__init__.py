from typing import Dict, List, Callable, Any
from mcp import types

# Import tool modules here
from . import add_text, update_text, remove_text, get_document_text, indesign_status, place_object, read_layout, format_text

_MODULES = [
    add_text,
    update_text,
    remove_text,
    get_document_text,
    indesign_status,
    place_object,
]

def list_tools() -> List[types.Tool]:
    tools = [m.get_tool() for m in _MODULES]
    # read_layoutは複数のツールを持つので特別に処理
    tools.extend(read_layout.get_tools())
    # format_textも複数のツールを持つので特別に処理
    tools.extend(format_text.get_tools())
    return tools

# name -> async run(arguments) -> List[types.TextContent]
RUNNERS: Dict[str, Callable[[Dict[str, Any]], Any]] = {m.get_tool().name: m.run for m in _MODULES}

# read_layoutの各ツールのランナーを追加
RUNNERS["read_document_info"] = read_layout.run_read_document_info
RUNNERS["read_pages_info"] = read_layout.run_read_pages_info
RUNNERS["read_text_frames"] = read_layout.run_read_text_frames
RUNNERS["read_graphic_frames"] = read_layout.run_read_graphic_frames

# format_textの各ツールのランナーを追加
RUNNERS["make_text_bold"] = format_text.run_make_text_bold
RUNNERS["mark_text"] = format_text.run_mark_text
RUNNERS["apply_tracking"] = format_text.run_apply_tracking
RUNNERS["justify_text"] = format_text.run_justify_text


