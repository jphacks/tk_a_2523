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

2. Clone the repository and navigate to the indesign-mcp directory:
   ```bash
   cd /path/to/tk_a_2523/indesign-mcp
   ```

3. Install dependencies with uv:
   ```bash
   uv sync
   ```

4. Configure Claude Desktop by adding to your `claude_desktop_config.json`:
   
   **macOS/Linux**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   
   ```json
    {
    "mcpServers": {
      "indesign": {
        "command": "uv",
        "args": [
          "run",
          "--directory",
          "/Users/YOUR_USERNAME/Desktop/tk_a_2523/indesign-mcp",
          "python",
          "server.py"
        ],
        "env": {}
      }
    }
   }
   ```
   
   **Note**: Replace `/Users/YOUR_USERNAME/Desktop/tk_a_2523/indesign-mcp` with the actual path to your indesign-mcp directory.

5. Ensure Adobe InDesign is installed and running

## Usage

The server provides the following tools accessible through Claude Desktop:

### add_text
Add text to an InDesign document.
- `text`: Text to add
- `position`: "start", "end", or "after_selection" (default: "end")

### update_text  
Update existing text in the document.
- `find_text`: Text to find
- `replace_text`: Replacement text
- `all_occurrences`: Replace all instances (default: false)

### remove_text
Remove text from the document.
- `text`: Text to remove
- `all_occurrences`: Remove all instances (default: false)

### get_document_text
Returns all text content from the active InDesign document.

### read_document_info
Read basic document information (name, page count, page size).

### read_pages_info
Read detailed page information (margins, columns, size for each page).
- `measurement_unit`: Measurement unit for dimensions - "millimeters" or "points" (default: "millimeters")

### read_text_frames
Read all text frames with their position, size, and content.
- `measurement_unit`: Measurement unit for dimensions - "millimeters" or "points" (default: "millimeters")

Returns: Array of text frames with page location, geometric bounds, dimensions, rotation, and text content.

### read_graphic_frames
Read all graphic frames (rectangles, polygons, ovals, graphic lines) with their position, size, and linked images.
- `measurement_unit`: Measurement unit for dimensions - "millimeters" or "points" (default: "millimeters")

Returns: Array of graphic frames with page location, geometric bounds, dimensions, rotation, and linked image information.

### make_text_bold
Make specific text bold (apply bold font style).
- `text`: The text to make bold
- `all_occurrences`: Apply to all occurrences of the text (default: true)

### mark_text
Mark/highlight specific text with color.
- `text`: The text to mark
- `color`: Mark color - "red", "yellow", "green", "blue", "magenta", or "cyan" (default: "yellow")
- `all_occurrences`: Apply to all occurrences of the text (default: true)

### apply_tracking
Apply letter spacing (tracking) to text to adjust spacing between characters.
- `text`: The text to apply tracking to
- `tracking`: Tracking value (positive for more space, negative for less space, 0 for default). Typical range: -50 to 200
- `all_occurrences`: Apply to all occurrences of the text (default: true)

### justify_text
Apply text justification (alignment) to selected text or text frame.
- `text`: The text to justify (optional - if not provided, applies to entire story)
- `justification`: Justification type - "left", "center", "right", "fully_justified", "left_justified", "center_justified", or "right_justified" (default: "fully_justified")

## Requirements

- Python 3.7+
- Adobe InDesign (tested with 2025)
- macOS (uses osascript for InDesign communication)
- Active InDesign document

## How it Works

The server communicates with InDesign via ExtendScript through macOS osascript, executing JavaScript code within InDesign's environment for text manipulation operations.