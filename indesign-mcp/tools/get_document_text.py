from typing import Any, Dict, List
from mcp import types
from utils import execute_extendscript


def get_tool() -> types.Tool:
    return types.Tool(
        name="get_document_text",
        description="Get all text content from the active InDesign document",
        inputSchema={"type": "object", "properties": {}},
    )


async def run(arguments: Dict[str, Any]) -> List[types.TextContent]:
    script = '''
    try {
        if (app.documents.length === 0) {
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }
        var doc = app.activeDocument;
        if (!doc) {
            throw new Error("No active document found.");
        }
        if (doc.stories.length === 0) {
            return "Document '" + doc.name + "' has no text content.";
        }
        var allText = "=== Content from '" + doc.name + "' ===\n\n";
        for (var i = 0; i < doc.stories.length; i++) {
            allText += "Story " + (i + 1) + ":\n";
            allText += doc.stories[i].contents + "\n\n";
        }
        allText;
    } catch (e) {
        "Error: " + e.message;
    }
    '''

    result = await execute_extendscript(script)
    if result["success"]:
        return [types.TextContent(type="text", text=f"Document text content:\n{result['result']}")]
    else:
        return [types.TextContent(type="text", text=f"Error getting document text: {result['error']}")]


