from typing import Any, Dict, List
from mcp import types
from utils import execute_extendscript


def get_tool() -> types.Tool:
    return types.Tool(
        name="indesign_status",
        description="Check InDesign application status and document information",
        inputSchema={"type": "object", "properties": {}},
    )


async def run(arguments: Dict[str, Any]) -> List[types.TextContent]:
    script = '''
    try {
        var status = "=== InDesign Status ===\n";
        status += "Application: " + app.name + " " + app.version + "\n";
        status += "Documents open: " + app.documents.length + "\n";
        if (app.documents.length > 0) {
            var doc = app.activeDocument;
            status += "Active document: " + doc.name + "\n";
            status += "Document stories: " + doc.stories.length + "\n";
            status += "Document pages: " + doc.pages.length + "\n";
            if (doc.stories.length > 0) {
                status += "\nFirst story preview: " + doc.stories[0].contents.substring(0, 100) + "...\n";
            }
        } else {
            status += "\nNo documents are currently open.\n";
            status += "Please open or create a document in InDesign.\n";
        }
        status;
    } catch (e) {
        "Error checking InDesign status: " + e.message;
    }
    '''

    result = await execute_extendscript(script)
    if result["success"]:
        return [types.TextContent(type="text", text=result['result'])]
    else:
        return [types.TextContent(type="text", text=f"Error checking InDesign status: {result['error']}")]


