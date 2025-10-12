from typing import Any, Dict, List
from mcp import types
from utils import execute_extendscript


def get_tool() -> types.Tool:
    return types.Tool(
        name="move_object",
        description="Move a page item by label or selection, using absolute or relative coordinates",
        inputSchema={
            "type": "object",
            "properties": {
                "label": {"type": "string", "description": "PageItem label to target (set in place_object)"},
                "use_selection": {"type": "boolean", "description": "Use current selection if true", "default": False},
                "pick": {"type": "string", "description": "Pick strategy when no label/selection: topmost/bottommost/leftmost/rightmost/frontmost/backmost",
                          "enum": ["topmost", "bottommost", "leftmost", "rightmost", "frontmost", "backmost"]},
                "x": {"type": "number", "description": "Absolute left position in points"},
                "y": {"type": "number", "description": "Absolute top position in points"},
                "dx": {"type": "number", "description": "Relative move in x (points)"},
                "dy": {"type": "number", "description": "Relative move in y (points)"},
                "page": {"type": "integer", "description": "1-based page number to search (optional)"}
            },
            "anyOf": [
                {"required": ["label"]},
                {"required": ["use_selection"]},
                {"required": ["pick"]}
            ]
        },
    )


async def run(arguments: Dict[str, Any]) -> List[types.TextContent]:
    label = arguments.get("label", "")
    use_selection = bool(arguments.get("use_selection", False))
    pick = arguments.get("pick", "")
    x = arguments.get("x")
    y = arguments.get("y")
    dx = arguments.get("dx")
    dy = arguments.get("dy")
    page = arguments.get("page")

    def _num_or_null(v):
        return "null" if v is None else str(v)

    x_js = _num_or_null(x)
    y_js = _num_or_null(y)
    dx_js = _num_or_null(dx)
    dy_js = _num_or_null(dy)
    page_js = _num_or_null(page)

    def _esc(s: str) -> str:
        return str(s).replace("\\", "\\\\").replace('"', '\\"')

    label_js = _esc(label)
    pick_js = _esc(pick)

    script = f'''
    try {{
        if (app.documents.length === 0) {{
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }}
        var doc = app.activeDocument;
        if (!doc) {{ throw new Error("No active document found."); }}

        function findByLabel(doc, label, pageIndexOrNull) {{
            var pages = doc.pages;
            if (pageIndexOrNull !== null) {{
                var idx = Math.max(0, Math.min(pages.length - 1, pageIndexOrNull - 1));
                var page = pages[idx];
                var items = page.allPageItems;
                for (var i=0;i<items.length;i++) {{ if (items[i].label === label) return items[i]; }}
                return null;
            }} else {{
                var items = doc.allPageItems;
                for (var i=0;i<items.length;i++) {{ if (items[i].label === label) return items[i]; }}
                return null;
            }}
        }}

        function findByPick(doc, pageIndexOrNull, pick) {{
            var items;
            if (pageIndexOrNull !== null) {{
                var idx = Math.max(0, Math.min(doc.pages.length - 1, pageIndexOrNull - 1));
                items = doc.pages[idx].allPageItems;
            }} else {{
                items = doc.allPageItems;
            }}
            if (!items || items.length === 0) return null;

            var choose = function(a, b) {{ return a; }};
            if (pick === "topmost") {{
                choose = function(a, b) {{ return (a.geometricBounds[0] <= b.geometricBounds[0]) ? a : b; }};
            }} else if (pick === "bottommost") {{
                choose = function(a, b) {{ return (a.geometricBounds[2] >= b.geometricBounds[2]) ? a : b; }};
            }} else if (pick === "leftmost") {{
                choose = function(a, b) {{ return (a.geometricBounds[1] <= b.geometricBounds[1]) ? a : b; }};
            }} else if (pick === "rightmost") {{
                choose = function(a, b) {{ return (a.geometricBounds[3] >= b.geometricBounds[3]) ? a : b; }};
            }} else if (pick === "frontmost") {{
                choose = function(a, b) {{ return (a.zOrderPosition >= b.zOrderPosition) ? a : b; }};
            }} else if (pick === "backmost") {{
                choose = function(a, b) {{ return (a.zOrderPosition <= b.zOrderPosition) ? a : b; }};
            }}
            var best = items[0];
            for (var i=1;i<items.length;i++) {{ best = choose(best, items[i]); }}
            return best;
        }}

        var target = null;
        if ({"true" if use_selection else "false"}) {{
            if (app.selection && app.selection.length > 0) {{
                target = app.selection[0];
            }} else {{
                throw new Error("No selection found.");
            }}
        }} else if ("{label_js}" !== "") {{
            target = findByLabel(doc, "{label_js}", {page_js});
            if (!target) {{ throw new Error("No page item found with label: {label_js}"); }}
        }} else if ("{pick_js}" !== "") {{
            target = findByPick(doc, {page_js}, "{pick_js}");
            if (!target) {{ throw new Error("No page item found by pick strategy: {pick_js}"); }}
        }} else {{
            throw new Error("Either label, use_selection or pick must be provided.");
        }}

        // Compute new bounds: [top, left, bottom, right]
        var gb = target.geometricBounds;
        var top = gb[0];
        var left = gb[1];
        var bottom = gb[2];
        var right = gb[3];

        if ({x_js} !== null && {y_js} !== null) {{
            var w = right - left;
            var h = bottom - top;
            left = {x_js};
            top = {y_js};
            right = left + w;
            bottom = top + h;
        }}
        if ({dx_js} !== null) {{
            left += {dx_js};
            right += {dx_js};
        }}
        if ({dy_js} !== null) {{
            top += {dy_js};
            bottom += {dy_js};
        }}

        target.geometricBounds = [top, left, bottom, right];
        "Moved item to (" + left + "," + top + ") size " + (right-left) + "x" + (bottom-top);
    }} catch (e) {{
        "Error: " + e.message;
    }}
    '''

    result = await execute_extendscript(script)
    if result["success"]:
        return [types.TextContent(type="text", text=f"Successfully moved object: {result['result']}")]
    else:
        return [types.TextContent(type="text", text=f"Error moving object: {result['error']}")]


