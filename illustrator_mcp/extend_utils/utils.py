import os
import subprocess
from pathlib import Path

from .json import json_definition


def execute_extend_script(script: str) -> str:
  base_dir = Path(os.path.expanduser("~")) / "illustrator-mcp-tmp"
  base_dir.mkdir(parents=True, exist_ok=True)

  jsx_path = (base_dir / "message.jsx").resolve()
  scpt_path = (base_dir / "message.scpt").resolve()

  to_pt_definition = """
function mmToPt(mm) {
  return mm * (72 / 25.4);
}

function toPt(value) {
  if (value.indexOf("mm") !== -1) {
    var mm = parseFloat(value.replace("mm", ""));
    return mmToPt(mm);
  }
  if (value.indexOf("Q") !== -1) {
    var mm = parseFloat(value.replace("Q", "")) / 4;
    return mmToPt(mm);
  }
  return parseFloat(value);
}
"""

  pt_to_mm_definition = """
function ptToMm(pt) {
  return pt * (25.4 / 72) + "mm";
}
"""

  get_document_definition = """
function getDocument() {
  if (app.documents.length > 0) {
    return app.activeDocument;
  }
  return app.documents.add();
}
"""

  get_page_item_definition = """
function getPageItem(uuid) {
  var doc = getDocument();
  for (var i = 0; i < doc.pageItems.length; i++) {
    if (doc.pageItems[i].note === uuid) {
      return doc.pageItems[i];
    }
  }
  return null;
}
"""

  create_uuid_definition = """
function createUUID() {
  return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, function(c) {
    var r = Math.random() * 16 | 0;
    if (c === "x") {
      return r.toString(16);
    } else {
      return (r & 0x3 | 0x8).toString(16);
    }
  });
}
"""

  script_definitions = [
    create_uuid_definition,
    get_document_definition,
    get_page_item_definition,
    json_definition,
    pt_to_mm_definition,
    to_pt_definition,
  ]

  combined = "\ufeff\n" + "\n".join(script_definitions) + "\n" + script
  jsx_path.write_text(combined, encoding="utf-8")

  apple_script = f"""tell application "Adobe Illustrator"
    set resultText to do javascript of file "{jsx_path}"
end tell
return resultText"""
  scpt_path.write_text(apple_script, encoding="utf-8")

  output = subprocess.check_output(["osascript", str(scpt_path)])
  return output.decode("utf-8")
