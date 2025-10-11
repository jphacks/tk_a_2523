from typing import List, Dict

from ..server import server
from ..extend_utils.utils import execute_extend_script


@server.tool()
async def select_items(uuids: List[str]) -> dict:
  script = """
var doc = getDocument();
var result = [];
var uuids = %(uuids)r;
for (var i = 0; i < doc.pageItems.length; i++) {
  var item = doc.pageItems[i];
  for (var j = 0; j < uuids.length; j++) {
    if (uuids[j] === item.note) {
      item.selected = true;
      break;
    }
  }
}
""" % {"uuids": uuids}
  execute_extend_script(script)
  return {"content": [{"type": "text", "text": "Objects selected."}]}


@server.tool()
async def group_items(uuids: List[str]) -> dict:
  script = """
var doc = getDocument();
var uuids = %(uuids)r;
var group = doc.groupItems.add();
for (var i = uuids.length - 1; i >= 0; i--) {
  var item = getPageItem(uuids[i]);
  item.moveToBeginning(group);
}
""" % {"uuids": uuids}
  execute_extend_script(script)
  return {"content": [{"type": "text", "text": "Objects grouped."}]}


@server.tool()
async def remove_items(uuids: List[str]) -> dict:
  script = """
var doc = getDocument();
var uuids = %(uuids)r;
for (var i = 0; i < doc.pageItems.length; i++) {
  var item = doc.pageItems[i];
  for (var j = 0; j < uuids.length; j++) {
    if (uuids[j] === item.note) {
      item.remove();
      break;
    }
  }
}
""" % {"uuids": uuids}
  execute_extend_script(script)
  return {"content": [{"type": "text", "text": "Objects removed."}]}


@server.tool()
async def mask_items(masks: List[Dict]) -> dict:
  script = """
var doc = getDocument();
var masks = %(masks)r;
for (var i = 0; i < masks.length; i++) {
  var maskInfo = masks[i];
  var group = doc.groupItems.add();

  // Add objects to be masked
  for (var j = 0; j < maskInfo.maskedUuids.length; j++) {
    var maskedItem = getPageItem(maskInfo.maskedUuids[j]);
    maskedItem.moveToBeginning(group);
  }

  // Add mask path
  var maskItem = getPageItem(maskInfo.maskUuid);
  maskItem.moveToBeginning(group);

  maskItem.clipping = true;
  group.clipped = true;
}
""" % {"masks": masks}
  execute_extend_script(script)
  return {"content": [{"type": "text", "text": "Objects masked."}]}
