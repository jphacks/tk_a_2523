from typing import Any, Dict, List
from mcp import types
from utils import execute_extendscript


def get_tool() -> types.Tool:
    return types.Tool(
        name="place_object",
        description="Place a rectangle or image on the active InDesign document",
        inputSchema={
            "type": "object",
            "properties": {
                "object_type": {
                    "type": "string",
                    "description": "Type of object to place",
                    "enum": ["rectangle", "image"],
                },
                "x": {"type": "number", "description": "Left position in points"},
                "y": {"type": "number", "description": "Top position in points"},
                "width": {"type": "number", "description": "Width in points"},
                "height": {"type": "number", "description": "Height in points"},
                "page": {"type": "integer", "description": "1-based page number", "default": 1},
                "file_path": {"type": "string", "description": "Image file path (required when object_type=image)"},
                "fill_color": {"type": "string", "description": "Swatch name for rectangle fill"},
                "stroke": {"type": "boolean", "description": "Apply 1pt black stroke", "default": False},
                "fit": {
                    "type": "string",
                    "description": "Image fitting when placing image",
                    "enum": ["none", "proportionally", "frame_to_content", "content_to_frame"],
                    "default": "proportionally",
                },
            },
            "required": ["object_type", "x", "y", "width", "height"],
        },
    )


async def run(arguments: Dict[str, Any]) -> List[types.TextContent]:
    object_type = arguments["object_type"]
    x = arguments["x"]
    y = arguments["y"]
    width = arguments["width"]
    height = arguments["height"]
    page = int(arguments.get("page", 1))
    file_path = arguments.get("file_path", "")
    fill_color = arguments.get("fill_color", "")
    stroke = bool(arguments.get("stroke", False))
    fit = arguments.get("fit", "proportionally")

    def _esc(s: str) -> str:
        return str(s).replace("\\", "\\\\").replace('"', '\\"')

    file_path_js = _esc(file_path)
    fill_color_js = _esc(fill_color)

    script = f'''
    try {{
        if (app.documents.length === 0) {{
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }}
        var doc = app.activeDocument;
        if (!doc) {{ throw new Error("No active document found."); }}
        if (doc.pages.length === 0) {{ throw new Error("Document has no pages."); }}
        var targetIndex = Math.max(0, Math.min(doc.pages.length - 1, {page} - 1));
        var pageRef = doc.pages[targetIndex];
        var top = {y};
        var left = {x};
        var bottom = {y} + {height};
        var right = {x} + {width};
        var resultMsg = "";
        if ("{object_type}" === "rectangle") {{
            var rect = pageRef.rectangles.add();
            rect.geometricBounds = [top, left, bottom, right];
            if ("{fill_color_js}" !== "") {{
                try {{ rect.fillColor = doc.swatches.itemByName("{fill_color_js}"); }} catch (_) {{ }}
            }} else {{
                try {{ rect.fillColor = doc.swatches.itemByName("None"); }} catch (_) {{ }}
            }}
            if ({"true" if stroke else "false"}) {{
                rect.strokeWeight = 1;
                try {{ rect.strokeColor = doc.swatches.itemByName("Black"); }} catch (_) {{ }}
            }} else {{
                rect.strokeWeight = 0;
                try {{ rect.strokeColor = doc.swatches.itemByName("None"); }} catch (_) {{ }}
            }}
            resultMsg = "Placed rectangle on page " + (targetIndex + 1) + " at (" + {x} + "," + {y} + ") size " + {width} + "x" + {height};
        }} else if ("{object_type}" === "image") {{
            if ("{file_path_js}" === "") {{ throw new Error("file_path is required when object_type=image"); }}
            var frame = pageRef.rectangles.add();
            frame.geometricBounds = [top, left, bottom, right];
            var fileObj = new File("{file_path_js}");
            if (!fileObj.exists) {{ throw new Error("Image file not found: {file_path_js}"); }}
            frame.place(fileObj);
            var fitMode = "{fit}";
            if (fitMode === "proportionally") {{ frame.fit(FitOptions.PROPORTIONALLY); }}
            else if (fitMode === "frame_to_content") {{ frame.fit(FitOptions.FRAME_TO_CONTENT); }}
            else if (fitMode === "content_to_frame") {{ frame.fit(FitOptions.CONTENT_TO_FRAME); }}
            if ({"true" if stroke else "false"}) {{
                frame.strokeWeight = 1;
                try {{ frame.strokeColor = doc.swatches.itemByName("Black"); }} catch (_) {{ }}
            }} else {{
                frame.strokeWeight = 0;
                try {{ frame.strokeColor = doc.swatches.itemByName("None"); }} catch (_) {{ }}
            }}
            resultMsg = "Placed image on page " + (targetIndex + 1) + " at (" + {x} + "," + {y} + ") size " + {width} + "x" + {height};
        }} else {{
            throw new Error("Unsupported object_type: {object_type}");
        }}
        resultMsg;
    }} catch (e) {{
        "Error: " + e.message;
    }}
    '''

    result = await execute_extendscript(script)
    if result["success"]:
        return [types.TextContent(type="text", text=f"Successfully placed object: {result['result']}")]
    else:
        return [types.TextContent(type="text", text=f"Error placing object: {result['error']}")]


