from typing import Any, Dict, List
from mcp import types
from utils import execute_extendscript
import json


def get_tools() -> List[types.Tool]:
    """複数のツールを返す"""
    return [
        types.Tool(
            name="read_document_info",
            description="Read basic document information (name, page count, page size)",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        types.Tool(
            name="read_pages_info",
            description="Read detailed page information (margins, columns, size for each page)",
            inputSchema={
                "type": "object",
                "properties": {
                    "measurement_unit": {
                        "type": "string",
                        "description": "Measurement unit for dimensions (millimeters or points)",
                        "enum": ["millimeters", "points"],
                        "default": "millimeters",
                    },
                },
            },
        ),
        types.Tool(
            name="read_text_frames",
            description="Read all text frames with their position, size, and content",
            inputSchema={
                "type": "object",
                "properties": {
                    "measurement_unit": {
                        "type": "string",
                        "description": "Measurement unit for dimensions (millimeters or points)",
                        "enum": ["millimeters", "points"],
                        "default": "millimeters",
                    },
                },
            },
        ),
        types.Tool(
            name="read_graphic_frames",
            description="Read all graphic frames (rectangles, polygons, ovals) with their position, size, and linked images",
            inputSchema={
                "type": "object",
                "properties": {
                    "measurement_unit": {
                        "type": "string",
                        "description": "Measurement unit for dimensions (millimeters or points)",
                        "enum": ["millimeters", "points"],
                        "default": "millimeters",
                    },
                },
            },
        ),
    ]


# 後方互換性のため
def get_tool() -> types.Tool:
    """デフォルトのツールを返す（read_document_info）"""
    return get_tools()[0]


async def run_read_document_info(arguments: Dict[str, Any]) -> List[types.TextContent]:
    """ドキュメント基本情報を取得"""
    script = '''
    try {
        if (app.documents.length === 0) {
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }
        
        var doc = app.activeDocument;
        if (!doc) {
            throw new Error("No active document found. Please make sure a document is active.");
        }

        var width = doc.documentPreferences.pageWidth;
        var height = doc.documentPreferences.pageHeight;
        var result = '{"name":"' + doc.name + '","pagesCount":' + doc.pages.length + ',"pageSize":{"width":' + width + ',"height":' + height + '}}';
        
        result;
    } catch (e) {
        "Error: " + e.message;
    }
    '''

    result = await execute_extendscript(script)
    
    if result["success"]:
        try:
            data = json.loads(result["result"])
            formatted_output = json.dumps(data, indent=2, ensure_ascii=False)
            return [types.TextContent(
                type="text",
                text=f"Document Information:\n\n{formatted_output}"
            )]
        except json.JSONDecodeError:
            return [types.TextContent(type="text", text=f"Result: {result['result']}")]
    else:
        return [types.TextContent(type="text", text=f"Error: {result['error']}")]


async def run_read_pages_info(arguments: Dict[str, Any]) -> List[types.TextContent]:
    """ページ詳細情報を取得"""
    measurement_unit = arguments.get("measurement_unit", "millimeters")
    
    measurement_unit_map = {
        "millimeters": "MeasurementUnits.MILLIMETERS",
        "points": "MeasurementUnits.POINTS",
    }
    
    measurement_unit_value = measurement_unit_map.get(measurement_unit, "MeasurementUnits.MILLIMETERS")

    script = f'''
    try {{
        if (app.documents.length === 0) {{
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }}
        
        var doc = app.activeDocument;
        if (!doc) {{
            throw new Error("No active document found. Please make sure a document is active.");
        }}

        doc.viewPreferences.horizontalMeasurementUnits = {measurement_unit_value};
        doc.viewPreferences.verticalMeasurementUnits = {measurement_unit_value};

        var pagesJson = [];
        for (var i = 0; i < doc.pages.length; i++) {{
            var p = doc.pages[i];
            var mp = p.marginPreferences;
            var pageItem = '{{"name":"' + p.name + '","margin":{{"top":' + mp.top + ',"left":' + mp.left + ',"right":' + mp.right + ',"bottom":' + mp.bottom + ',"columnCount":' + mp.columnCount + ',"columnGutter":' + mp.columnGutter + '}},"size":{{"width":' + doc.documentPreferences.pageWidth + ',"height":' + doc.documentPreferences.pageHeight + '}}}}';
            pagesJson.push(pageItem);
        }}

        var result = '{{"pages":[' + pagesJson.join(',') + '],"measurementUnit":"{measurement_unit}"}}';
        result;
    }} catch (e) {{
        "Error: " + e.message;
    }}
    '''

    result = await execute_extendscript(script)
    
    if result["success"]:
        try:
            data = json.loads(result["result"])
            formatted_output = json.dumps(data, indent=2, ensure_ascii=False)
            return [types.TextContent(
                type="text",
                text=f"Pages Information:\n\n{formatted_output}"
            )]
        except json.JSONDecodeError:
            return [types.TextContent(type="text", text=f"Result: {result['result']}")]
    else:
        return [types.TextContent(type="text", text=f"Error: {result['error']}")]


async def run_read_text_frames(arguments: Dict[str, Any]) -> List[types.TextContent]:
    """テキストフレーム情報を取得"""
    measurement_unit = arguments.get("measurement_unit", "millimeters")
    
    measurement_unit_map = {
        "millimeters": "MeasurementUnits.MILLIMETERS",
        "points": "MeasurementUnits.POINTS",
    }
    
    measurement_unit_value = measurement_unit_map.get(measurement_unit, "MeasurementUnits.MILLIMETERS")

    script = f'''
    try {{
        if (app.documents.length === 0) {{
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }}
        
        var doc = app.activeDocument;
        if (!doc) {{
            throw new Error("No active document found. Please make sure a document is active.");
        }}

        doc.viewPreferences.horizontalMeasurementUnits = {measurement_unit_value};
        doc.viewPreferences.verticalMeasurementUnits = {measurement_unit_value};

        var textFramesJson = [];
        var items = doc.allPageItems;
        
        for (var j = 0; j < items.length; j++) {{
            var it = items[j];
            var kind = it.constructor && it.constructor.name;
            
            if (kind !== "TextFrame") continue;

            var gb = it.geometricBounds;
            var w = gb[3] - gb[1];
            var h = gb[2] - gb[0];

            var textContent = "";
            try {{
                textContent = it.contents;
                // エスケープ処理
                textContent = textContent.replace(/\\\\/g, "\\\\\\\\").replace(/"/g, '\\\\"').replace(/\\n/g, "\\\\n").replace(/\\r/g, "\\\\r").replace(/\\t/g, "\\\\t");
            }} catch(e) {{}}

            var pageName = it.parentPage ? it.parentPage.name : "null";
            var frameItem = '{{"page":"' + pageName + '","geometricBounds":[' + gb[0] + ',' + gb[1] + ',' + gb[2] + ',' + gb[3] + '],"width":' + w + ',"height":' + h + ',"rotation":' + (it.absoluteRotationAngle || 0) + ',"text":"' + textContent + '"}}';
            textFramesJson.push(frameItem);
        }}

        var result = '{{"textFrames":[' + textFramesJson.join(',') + '],"count":' + textFramesJson.length + ',"measurementUnit":"{measurement_unit}"}}';
        result;
    }} catch (e) {{
        "Error: " + e.message;
    }}
    '''

    result = await execute_extendscript(script)
    
    if result["success"]:
        try:
            data = json.loads(result["result"])
            formatted_output = json.dumps(data, indent=2, ensure_ascii=False)
            return [types.TextContent(
                type="text",
                text=f"Text Frames:\n\n{formatted_output}"
            )]
        except json.JSONDecodeError:
            return [types.TextContent(type="text", text=f"Result: {result['result']}")]
    else:
        return [types.TextContent(type="text", text=f"Error: {result['error']}")]


async def run_read_graphic_frames(arguments: Dict[str, Any]) -> List[types.TextContent]:
    """グラフィックフレーム情報を取得"""
    measurement_unit = arguments.get("measurement_unit", "millimeters")
    
    measurement_unit_map = {
        "millimeters": "MeasurementUnits.MILLIMETERS",
        "points": "MeasurementUnits.POINTS",
    }
    
    measurement_unit_value = measurement_unit_map.get(measurement_unit, "MeasurementUnits.MILLIMETERS")

    script = f'''
    try {{
        if (app.documents.length === 0) {{
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }}
        
        var doc = app.activeDocument;
        if (!doc) {{
            throw new Error("No active document found. Please make sure a document is active.");
        }}

        doc.viewPreferences.horizontalMeasurementUnits = {measurement_unit_value};
        doc.viewPreferences.verticalMeasurementUnits = {measurement_unit_value};

        var graphicFramesJson = [];
        var items = doc.allPageItems;
        var validKinds = ["Rectangle", "Polygon", "Oval", "GraphicLine"];
        
        for (var j = 0; j < items.length; j++) {{
            var it = items[j];
            var kind = it.constructor && it.constructor.name;
            
            var isValidKind = false;
            for (var k = 0; k < validKinds.length; k++) {{
                if (kind === validKinds[k]) {{
                    isValidKind = true;
                    break;
                }}
            }}
            if (!isValidKind) continue;

            var gb = it.geometricBounds;
            var w = gb[3] - gb[1];
            var h = gb[2] - gb[0];

            var linkJson = "null";
            try {{
                if (it.images && it.images.length > 0 && it.images[0].itemLink) {{
                    var l = it.images[0].itemLink;
                    var linkName = l.name.replace(/\\\\/g, "\\\\\\\\").replace(/"/g, '\\\\"');
                    var linkPath = l.filePath.replace(/\\\\/g, "\\\\\\\\").replace(/"/g, '\\\\"');
                    linkJson = '{{"name":"' + linkName + '","path":"' + linkPath + '"}}';
                }}
            }} catch(e) {{}}

            var pageName = it.parentPage ? it.parentPage.name : "null";
            var frameItem = '{{"kind":"' + kind + '","page":"' + pageName + '","geometricBounds":[' + gb[0] + ',' + gb[1] + ',' + gb[2] + ',' + gb[3] + '],"width":' + w + ',"height":' + h + ',"rotation":' + (it.absoluteRotationAngle || 0) + ',"link":' + linkJson + '}}';
            graphicFramesJson.push(frameItem);
        }}

        var result = '{{"graphicFrames":[' + graphicFramesJson.join(',') + '],"count":' + graphicFramesJson.length + ',"measurementUnit":"{measurement_unit}"}}';
        result;
    }} catch (e) {{
        "Error: " + e.message;
    }}
    '''

    result = await execute_extendscript(script)
    
    if result["success"]:
        try:
            data = json.loads(result["result"])
            formatted_output = json.dumps(data, indent=2, ensure_ascii=False)
            return [types.TextContent(
                type="text",
                text=f"Graphic Frames:\n\n{formatted_output}"
            )]
        except json.JSONDecodeError:
            return [types.TextContent(type="text", text=f"Result: {result['result']}")]
    else:
        return [types.TextContent(type="text", text=f"Error: {result['error']}")]


# ルーティング関数
async def run(arguments: Dict[str, Any]) -> List[types.TextContent]:
    """デフォルトのrun関数（read_document_infoを実行）"""
    return await run_read_document_info(arguments)
