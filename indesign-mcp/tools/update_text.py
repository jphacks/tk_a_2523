from typing import Any, Dict, List
from mcp import types
from utils import execute_extendscript


def get_tool() -> types.Tool:
    return types.Tool(
        name="update_text",
        description="Update existing text in an InDesign document",
        inputSchema={
            "type": "object",
            "properties": {
                "find_text": {"type": "string", "description": "Text to find and replace"},
                "replace_text": {"type": "string", "description": "Text to replace with"},
                "all_occurrences": {
                    "type": "boolean",
                    "description": "Replace all occurrences or just the first",
                    "default": False,
                },
            },
            "required": ["find_text", "replace_text"],
        },
    )


async def run(arguments: Dict[str, Any]) -> List[types.TextContent]:
    find_text = arguments["find_text"]
    replace_text = arguments["replace_text"]
    all_occurrences = arguments.get("all_occurrences", False)

    # テキストのエスケープ処理
    escaped_find = find_text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r")
    escaped_replace = replace_text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r")

    script = f'''
    try {{
        if (app.documents.length === 0) {{
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }}
        var doc = app.activeDocument;
        if (!doc) {{
            throw new Error("No active document found.");
        }}
        app.findGrepPreferences = NothingEnum.nothing;
        app.changeGrepPreferences = NothingEnum.nothing;
        app.findGrepPreferences.findWhat = "{escaped_find}";
        app.changeGrepPreferences.changeTo = "{escaped_replace}";
        var found = doc.changeGrep({"true" if all_occurrences else "false"});
        app.findGrepPreferences = NothingEnum.nothing;
        app.changeGrepPreferences = NothingEnum.nothing;
        "Replaced " + found.length + " occurrence(s) in " + doc.name;
    }} catch (e) {{
        "Error: " + e.message;
    }}
    '''

    result = await execute_extendscript(script)
    if result["success"]:
        return [types.TextContent(type="text", text=f"Successfully updated text: {result['result']}")]
    else:
        return [types.TextContent(type="text", text=f"Error updating text: {result['error']}")]


