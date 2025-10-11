from typing import Any, Dict, List
from mcp import types
from utils import execute_extendscript


def get_tool() -> types.Tool:
    return types.Tool(
        name="remove_text",
        description="Remove text from an InDesign document",
        inputSchema={
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text to remove from the document"},
                "all_occurrences": {
                    "type": "boolean",
                    "description": "Remove all occurrences or just the first",
                    "default": False,
                },
            },
            "required": ["text"],
        },
    )


async def run(arguments: Dict[str, Any]) -> List[types.TextContent]:
    text = arguments["text"]
    all_occurrences = arguments.get("all_occurrences", False)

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
        app.findGrepPreferences.findWhat = "{text}";
        app.changeGrepPreferences.changeTo = "";
        var found = doc.changeGrep({"true" if all_occurrences else "false"});
        app.findGrepPreferences = NothingEnum.nothing;
        app.changeGrepPreferences = NothingEnum.nothing;
        "Removed " + found.length + " occurrence(s) from " + doc.name;
    }} catch (e) {{
        "Error: " + e.message;
    }}
    '''

    result = await execute_extendscript(script)
    if result["success"]:
        return [types.TextContent(type="text", text=f"Successfully removed text: {result['result']}")]
    else:
        return [types.TextContent(type="text", text=f"Error removing text: {result['error']}")]


