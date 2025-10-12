from typing import Any, Dict, List
from mcp import types
from utils import execute_extendscript


def get_tool() -> types.Tool:
    return types.Tool(
        name="add_text",
        description="Add text to an InDesign document",
        inputSchema={
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The text to add to the document"},
                "position": {
                    "type": "string",
                    "description": "Position to add text (start, end, or after_selection)",
                    "enum": ["start", "end", "after_selection"],
                    "default": "end",
                },
            },
            "required": ["text"],
        },
    )


async def run(arguments: Dict[str, Any]) -> List[types.TextContent]:
    text = arguments["text"]
    position = arguments.get("position", "end")

    script = f'''
    try {{
        if (app.documents.length === 0) {{
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }}
        var doc = app.activeDocument;
        if (!doc) {{
            throw new Error("No active document found. Please make sure a document is active.");
        }}
        if (doc.stories.length === 0) {{
            throw new Error("Document has no text stories. Please add a text frame first.");
        }}
        var story = doc.stories[0];
        var insertionPoint;
        if ("{position}" === "start") {{
            insertionPoint = story.insertionPoints[0];
        }} else if ("{position}" === "end") {{
            insertionPoint = story.insertionPoints[-1];
        }} else {{
            insertionPoint = story.insertionPoints[-1];
        }}
        insertionPoint.contents = "{text}";
        "Text added successfully to " + doc.name;
    }} catch (e) {{
        "Error: " + e.message;
    }}
    '''

    result = await execute_extendscript(script)
    if result["success"]:
        return [types.TextContent(type="text", text=f"Successfully added text: '{text}'")]
    else:
        return [types.TextContent(type="text", text=f"Error adding text: {result['error']}")]


