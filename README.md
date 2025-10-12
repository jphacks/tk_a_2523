# サンプル（プロダクト名）

[![IMAGE ALT TEXT HERE](https://jphacks.com/wp-content/uploads/2025/05/JPHACKS2025_ogp.jpg)](https://www.youtube.com/watch?v=lA9EluZugD8)

## 製品概要
### 背景(製品開発のきっかけ、課題等）
### 製品説明（具体的な製品の説明）
### 特長
#### 1. 特長1
#### 2. 特長2
#### 3. 特長3

### 解決出来ること
### 今後の展望
### 注力したこと（こだわり等）
* 
* 

## 開発技術
### 活用した技術
#### API・データ
* 
* 

#### フレームワーク・ライブラリ・モジュール
* 
* 

#### デバイス
* 
* 

### 独自技術
#### ハッカソンで開発した独自機能・技術
* 独自で開発したものの内容をこちらに記載してください
* 特に力を入れた部分をファイルリンク、またはcommit_idを記載してください。

## Setup

1. Install uv if you haven't already:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. Install dependencies:
   ```bash
   uv sync
   ```

3. Configure Claude Desktop by adding to your `claude_desktop_config.json`:
   ```json
    {
    "mcpServers": {
      "indesign": {
        "command": "/Users/takara/.local/bin/uv",
        "args": [
          "run",
          "--directory",
          "/Users/takara/Desktop/tk_a_2523/indesign-mcp",
          "python",
          "server.py"
        ],
        "env": {}
      }
    }
   }
   ```

3. Ensure Adobe InDesign is installed and running

## Usage

The server provides tools accessible through Claude Desktop:

### add_text
- `text`: Text to add
- `position`: "start", "end", or "after_selection" (default: "end")

### update_text  
- `find_text`: Text to find
- `replace_text`: Replacement text
- `all_occurrences`: Replace all instances (default: false)

### remove_text
- `text`: Text to remove
- `all_occurrences`: Remove all instances (default: false)

### get_document_text
Returns all text content from the active InDesign document.

### place_object
- `object_type`: "rectangle" or "image"
- `x`, `y`: Top-left in points
- `width`, `height`: Size in points
- `page`: 1-based page number (default: 1)
- `file_path`: Required when `object_type` is "image"
- `fill_color`: CMYK like `cmyk(C,M,Y,K)`（推奨）, or HEX `#RRGGBB`, or swatch name (e.g., `Paper`, `Black`, `None`)
- `stroke`: Whether to apply 1pt black stroke (default: false)
- `fit`: Image fitting for images: "none" | "proportionally" | "frame_to_content" | "content_to_frame" (default: "proportionally")

Examples:
```json
{
  "tool": "place_object",
  "arguments": {"object_type": "rectangle", "x": 100, "y": 100, "width": 200, "height": 150, "page": 1, "fill_color": "cmyk(0,60,100,0)", "stroke": true}
}
```

```json
{
  "tool": "place_object",
  "arguments": {"object_type": "image", "x": 72, "y": 72, "width": 300, "height": 200, "page": 2, "file_path": "/path/to/image.jpg", "fit": "proportionally", "stroke": false}
}
```

## Requirements

- Python 3.7+
- Adobe InDesign (tested with 2025)
- macOS (uses osascript for InDesign communication)
- Active InDesign document

## How it Works

The server communicates with InDesign via ExtendScript through macOS osascript, executing JavaScript code within InDesign's environment for text manipulation operations.