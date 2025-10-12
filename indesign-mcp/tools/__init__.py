from typing import Dict, List, Callable, Any
from mcp import types

# Import tool modules here
from . import add_text, update_text, remove_text, get_document_text, indesign_status, place_object, move_object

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
    return [m.get_tool() for m in _MODULES]

# name -> async run(arguments) -> List[types.TextContent]
RUNNERS: Dict[str, Callable[[Dict[str, Any]], Any]] = {m.get_tool().name: m.run for m in _MODULES}


