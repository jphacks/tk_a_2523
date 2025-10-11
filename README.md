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


# illustrator-mcp (Python)

An MCP server for Adobe Illustrator (macOS only), rewritten in Python.

## Usage

Add the following to your MCP client configuration file (e.g., Claude Desktop config).

### Using uv (recommended)

```json
{
  "mcpServers": {
    "illustrator": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/tk_a_2523",
        "run",
        "illustrator-mcp"
      ]
    }
  }
}
```

### Using Python directly

```json
{
  "mcpServers": {
    "illustrator": {
      "command": "python3",
      "args": [
        "-m", "illustrator_mcp"
      ],
      "env": {
        "PYTHONPATH": "/path/to/tk_a_2523/botyu"
      }
    }
  }
}
```

This will launch the server via stdio. The server communicates with Adobe Illustrator by generating ExtendScript and invoking it through AppleScript (`osascript`). Illustrator will be launched automatically if needed.

## Development

### Using uv (recommended)

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync

# Run the server
uv run illustrator-mcp

# Or run via module
uv run python -m illustrator_mcp

# Run tests
uv run pytest
```

### Using pip

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m illustrator_mcp
```
