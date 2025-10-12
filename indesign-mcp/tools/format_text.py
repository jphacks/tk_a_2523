from typing import Any, Dict, List
from mcp import types
from utils import execute_extendscript


def get_tools() -> List[types.Tool]:
    """複数のフォーマットツールを返す"""
    return [
        types.Tool(
            name="make_text_bold",
            description="Make specific text bold (apply bold font style)",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to make bold"
                    },
                    "all_occurrences": {
                        "type": "boolean",
                        "description": "Apply to all occurrences of the text (default: true)",
                        "default": True,
                    },
                },
                "required": ["text"],
            },
        ),
        types.Tool(
            name="mark_text",
            description="Mark/highlight specific text with color or background",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to mark"
                    },
                    "color": {
                        "type": "string",
                        "description": "Mark color (red, yellow, green, blue, or custom RGB values)",
                        "enum": ["red", "yellow", "green", "blue", "magenta", "cyan"],
                        "default": "yellow",
                    },
                    "all_occurrences": {
                        "type": "boolean",
                        "description": "Apply to all occurrences of the text (default: true)",
                        "default": True,
                    },
                },
                "required": ["text"],
            },
        ),
        types.Tool(
            name="apply_tracking",
            description="Apply letter spacing (tracking) to text to adjust spacing between characters",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to apply tracking to"
                    },
                    "tracking": {
                        "type": "number",
                        "description": "Tracking value (positive for more space, negative for less space, 0 for default). Typical range: -50 to 200",
                        "default": 0,
                    },
                    "all_occurrences": {
                        "type": "boolean",
                        "description": "Apply to all occurrences of the text (default: true)",
                        "default": True,
                    },
                },
                "required": ["text", "tracking"],
            },
        ),
        types.Tool(
            name="justify_text",
            description="Apply text justification (alignment) to selected text or text frame",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to justify (optional - if not provided, applies to entire story)"
                    },
                    "justification": {
                        "type": "string",
                        "description": "Justification type",
                        "enum": ["left", "center", "right", "fully_justified", "left_justified", "center_justified", "right_justified"],
                        "default": "fully_justified",
                    },
                },
            },
        ),
    ]


# 後方互換性のため
def get_tool() -> types.Tool:
    """デフォルトのツールを返す（make_text_bold）"""
    return get_tools()[0]


async def run_make_text_bold(arguments: Dict[str, Any]) -> List[types.TextContent]:
    """テキストを太字にする"""
    text = arguments["text"]
    all_occurrences = arguments.get("all_occurrences", True)
    
    # テキストのエスケープ処理
    escaped_text = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r")
    
    # all_occurrencesの値をJavaScript用に変換
    find_all = "true" if all_occurrences else "false"

    script = f'''
    try {{
        if (app.documents.length === 0) {{
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }}
        
        var doc = app.activeDocument;
        if (!doc) {{
            throw new Error("No active document found. Please make sure a document is active.");
        }}
        
        app.findGrepPreferences = NothingEnum.nothing;
        app.changeGrepPreferences = NothingEnum.nothing;
        
        app.findGrepPreferences.findWhat = "{escaped_text}";
        
        var changed = doc.changeGrep({find_all});
        var count = 0;
        
        // 各検索結果に太字を適用
        for (var i = 0; i < changed.length; i++) {{
            try {{
                var foundText = changed[i];
                var currentFont = foundText.appliedFont;
                var currentFontFamily = currentFont.fontFamily;
                
                // フォントファミリー内でBoldスタイルを探す
                var boldStyle = null;
                var availableFonts = app.fonts;
                for (var j = 0; j < availableFonts.length; j++) {{
                    var font = availableFonts[j];
                    if (font.fontFamily === currentFontFamily) {{
                        var styleName = font.fontStyleName.toLowerCase();
                        if (styleName.indexOf("bold") !== -1 && styleName.indexOf("italic") === -1) {{
                            boldStyle = font.fontStyleName;
                            break;
                        }}
                    }}
                }}
                
                // Boldスタイルが見つかった場合は適用、見つからない場合はfaux boldを使用
                if (boldStyle) {{
                    foundText.fontStyle = boldStyle;
                }} else {{
                    // faux bold (疑似太字)を適用
                    foundText.strokeWeight = 0.5;
                    foundText.fillColor = foundText.fillColor; // 塗りを維持
                }}
                count++;
            }} catch (e) {{
                // 個別のエラーは無視して続行
            }}
        }}
        
        app.findGrepPreferences = NothingEnum.nothing;
        app.changeGrepPreferences = NothingEnum.nothing;
        
        "Successfully made bold: " + count + " occurrence(s) of text";
    }} catch (e) {{
        "Error: " + e.message;
    }}
    '''

    result = await execute_extendscript(script)
    if result["success"]:
        return [types.TextContent(type="text", text=result["result"])]
    else:
        return [types.TextContent(type="text", text=f"Error: {result['error']}")]


async def run_mark_text(arguments: Dict[str, Any]) -> List[types.TextContent]:
    """テキストをマーク（色付け）する"""
    text = arguments["text"]
    color = arguments.get("color", "yellow")
    all_occurrences = arguments.get("all_occurrences", True)
    
    # テキストのエスケープ処理
    escaped_text = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r")
    
    # all_occurrencesの値をJavaScript用に変換
    find_all = "true" if all_occurrences else "false"
    
    # 色のマッピング
    color_map = {
        "red": "[255, 0, 0]",
        "yellow": "[255, 255, 0]",
        "green": "[0, 255, 0]",
        "blue": "[0, 0, 255]",
        "magenta": "[255, 0, 255]",
        "cyan": "[0, 255, 255]",
    }
    
    color_value = color_map.get(color, "[255, 255, 0]")

    script = f'''
    try {{
        if (app.documents.length === 0) {{
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }}
        
        var doc = app.activeDocument;
        if (!doc) {{
            throw new Error("No active document found. Please make sure a document is active.");
        }}
        
        // 色を作成または取得
        var colorName = "{color}_highlight";
        var highlightColor;
        try {{
            highlightColor = doc.colors.item(colorName);
            if (!highlightColor.isValid) {{
                highlightColor = doc.colors.add();
                highlightColor.name = colorName;
                highlightColor.model = ColorModel.PROCESS;
                highlightColor.space = ColorSpace.RGB;
                highlightColor.colorValue = {color_value};
            }}
        }} catch(e) {{
            highlightColor = doc.colors.add();
            highlightColor.name = colorName;
            highlightColor.model = ColorModel.PROCESS;
            highlightColor.space = ColorSpace.RGB;
            highlightColor.colorValue = {color_value};
        }}
        
        app.findGrepPreferences = NothingEnum.nothing;
        app.changeGrepPreferences = NothingEnum.nothing;
        
        app.findGrepPreferences.findWhat = "{escaped_text}";
        app.changeGrepPreferences.fillColor = highlightColor;
        
        var changed = doc.changeGrep({find_all});
        var count = changed.length;
        
        app.findGrepPreferences = NothingEnum.nothing;
        app.changeGrepPreferences = NothingEnum.nothing;
        
        "Successfully marked " + count + " occurrence(s) of text with {color} color";
    }} catch (e) {{
        "Error: " + e.message;
    }}
    '''

    result = await execute_extendscript(script)
    if result["success"]:
        return [types.TextContent(type="text", text=result["result"])]
    else:
        return [types.TextContent(type="text", text=f"Error: {result['error']}")]


async def run_apply_tracking(arguments: Dict[str, Any]) -> List[types.TextContent]:
    """テキストにトラッキング（文字間隔）を適用する"""
    text = arguments["text"]
    tracking = arguments.get("tracking", 0)
    all_occurrences = arguments.get("all_occurrences", True)
    
    # テキストのエスケープ処理
    escaped_text = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r")
    
    # all_occurrencesの値をJavaScript用に変換
    find_all = "true" if all_occurrences else "false"

    script = f'''
    try {{
        if (app.documents.length === 0) {{
            throw new Error("No documents are open in InDesign. Please open a document first.");
        }}
        
        var doc = app.activeDocument;
        if (!doc) {{
            throw new Error("No active document found. Please make sure a document is active.");
        }}
        
        app.findGrepPreferences = NothingEnum.nothing;
        app.changeGrepPreferences = NothingEnum.nothing;
        
        app.findGrepPreferences.findWhat = "{escaped_text}";
        app.changeGrepPreferences.tracking = {tracking};
        
        var changed = doc.changeGrep({find_all});
        var count = changed.length;
        
        app.findGrepPreferences = NothingEnum.nothing;
        app.changeGrepPreferences = NothingEnum.nothing;
        
        "Successfully applied tracking ({tracking}) to " + count + " occurrence(s) of text";
    }} catch (e) {{
        "Error: " + e.message;
    }}
    '''

    result = await execute_extendscript(script)
    if result["success"]:
        return [types.TextContent(type="text", text=result["result"])]
    else:
        return [types.TextContent(type="text", text=f"Error: {result['error']}")]


async def run_justify_text(arguments: Dict[str, Any]) -> List[types.TextContent]:
    """テキストの均等割付を適用する"""
    text = arguments.get("text", "")
    justification = arguments.get("justification", "fully_justified")
    
    # 均等割付のマッピング
    justification_map = {
        "left": "Justification.LEFT_ALIGN",
        "center": "Justification.CENTER_ALIGN",
        "right": "Justification.RIGHT_ALIGN",
        "fully_justified": "Justification.FULLY_JUSTIFIED",
        "left_justified": "Justification.LEFT_JUSTIFIED",
        "center_justified": "Justification.CENTER_JUSTIFIED",
        "right_justified": "Justification.RIGHT_JUSTIFIED",
    }
    
    justification_value = justification_map.get(justification, "Justification.FULLY_JUSTIFIED")
    
    if text:
        # 特定のテキストに適用
        escaped_text = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r")
        
        script = f'''
        try {{
            if (app.documents.length === 0) {{
                throw new Error("No documents are open in InDesign. Please open a document first.");
            }}
            
            var doc = app.activeDocument;
            if (!doc) {{
                throw new Error("No active document found. Please make sure a document is active.");
            }}
            
            app.findGrepPreferences = NothingEnum.nothing;
            app.changeGrepPreferences = NothingEnum.nothing;
            
            app.findGrepPreferences.findWhat = "{escaped_text}";
            
            var found = doc.findGrep(true);
            var count = 0;
            
            for (var i = 0; i < found.length; i++) {{
                try {{
                    found[i].paragraphs[0].justification = {justification_value};
                    count++;
                }} catch(e) {{}}
            }}
            
            app.findGrepPreferences = NothingEnum.nothing;
            app.changeGrepPreferences = NothingEnum.nothing;
            
            "Successfully applied {justification} justification to " + count + " paragraph(s)";
        }} catch (e) {{
            "Error: " + e.message;
        }}
        '''
    else:
        # ストーリー全体に適用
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
            var count = 0;
            
            for (var i = 0; i < story.paragraphs.length; i++) {{
                story.paragraphs[i].justification = {justification_value};
                count++;
            }}
            
            "Successfully applied {justification} justification to " + count + " paragraph(s) in the first story";
        }} catch (e) {{
            "Error: " + e.message;
        }}
        '''

    result = await execute_extendscript(script)
    if result["success"]:
        return [types.TextContent(type="text", text=result["result"])]
    else:
        return [types.TextContent(type="text", text=f"Error: {result['error']}")]


# ルーティング関数
async def run(arguments: Dict[str, Any]) -> List[types.TextContent]:
    """デフォルトのrun関数（make_text_boldを実行）"""
    return await run_make_text_bold(arguments)
