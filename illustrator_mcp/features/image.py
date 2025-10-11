from typing import List

from ..server import server
from ..extend_utils.utils import execute_extend_script


@server.tool()
async def create_images(paths: List[str]) -> dict:
  script = """
var doc = getDocument();
var paths = %(paths)r;
var result = [];
for (var i = 0; i < paths.length; i++) {
  var image = doc.placedItems.add();
  image.file = new File(paths[i]);
  image.note = createUUID();
  result.push({{ uuid: image.note }});
}
JSON.stringify(result);
""" % {"paths": paths}
  output = execute_extend_script(script)
  return {"content": [{"type": "text", "text": f"Placed successfully.\n\n{output}"}]}


@server.tool()
async def list_images() -> dict:
  script = """
var doc = getDocument();
var result = [];
for (var i = 0; i < doc.placedItems.length; i++) {
  var item = doc.placedItems[i];
  if (!item.note) {
    item.note = createUUID();
  }
  result.push({
    uuid: item.note,
    path: item.file.name,
    x: ptToMm(item.left),
    y: ptToMm(-item.top),
    width: ptToMm(item.width),
    height: ptToMm(item.height),
    selected: item.selected,
  });
}
JSON.stringify(result);
"""
  output = execute_extend_script(script)
  return {"content": [{"type": "text", "text": f"Retrieved successfully.\n\n{output}"}]}


@server.tool()
async def change_images(changes: List[dict]) -> dict:
  script = """
var inputs = %(changes)r;

for (var i = 0; i < inputs.length; i++) {
  var item = getPageItem(inputs[i].uuid);
  if (inputs[i].file) {
    item.file = new File(inputs[i].file);
  }
  if (inputs[i].x) {
    item.left = toPt(inputs[i].x);
  }
  if (inputs[i].y) {
    item.top = -toPt(inputs[i].y);
  }
  if (inputs[i].width) {
    var afterWidth = toPt(inputs[i].width);
    if (inputs[i].maintainAspectRatio) {
      item.height = afterWidth * (item.height / item.width);
    }
    item.width = afterWidth;
  }
  if (inputs[i].height) {
    var afterHeight = toPt(inputs[i].height);
    if (inputs[i].maintainAspectRatio) {
      item.width = afterHeight * (item.width / item.height);
    }
    item.height = afterHeight;
  }
}
""" % {"changes": changes}
  execute_extend_script(script)
  return {"content": [{"type": "text", "text": "Changed successfully."}]}
