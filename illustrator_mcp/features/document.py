from typing import Optional

from ..server import server
from ..extend_utils.utils import execute_extend_script


@server.tool()
async def open_document(path: str) -> dict:
  script = """
const file = new File("%(path)s");
var doc = app.open(file);
""" % {"path": path}
  execute_extend_script(script)
  return {"content": [{"type": "text", "text": "Document opened."}]}


@server.tool()
async def create_document(width: str, height: str) -> dict:
  script = """
var doc = app.documents.add();
doc.artboards[0].artboardRect = [0, 0, toPt("%(width)s"), -toPt("%(height)s")];
""" % {"width": width, "height": height}
  execute_extend_script(script)
  return {"content": [{"type": "text", "text": "Document created."}]}


@server.tool()
async def save_document(path: Optional[str] = None) -> dict:
  file_path = path or ""
  script = """
var doc = getDocument();
var filePath = "%(file_path)s";
var newFile = new File(filePath);
var pdfOptions = new PDFSaveOptions();

if (filePath !== "") {
  if (filePath.indexOf(".pdf") !== -1) {
    doc.saveAs(newFile, pdfOptions);
  } else {
    doc.saveAs(newFile);
  }
} else {
  doc.save();
}
""" % {"file_path": file_path}
  execute_extend_script(script)
  return {"content": [{"type": "text", "text": "Document saved."}]}


@server.tool()
async def duplicate_artboard(count: int) -> dict:
  script = """
var doc = getDocument();
var sourceArtboard = doc.artboards[0];

var artboardRect = sourceArtboard.artboardRect;
var left = artboardRect[0];
var top = artboardRect[1];
var width = artboardRect[2] - artboardRect[0];
var height = artboardRect[1] - artboardRect[3];

doc.artboards.setActiveArtboardIndex(0);
app.executeMenuCommand("selectall");
app.executeMenuCommand("copy");

for (var i = 0; i < %(count)d; i++) {
  var newLeft = left + width + width * i + 5 * (i + 1);
  doc.artboards.add([newLeft, top, newLeft + width, top - height]);

  var newIndex = doc.artboards.length - 1;
  doc.artboards.setActiveArtboardIndex(newIndex);
  app.executeMenuCommand("pasteInPlace");
}
""" % {"count": count}
  execute_extend_script(script)
  return {"content": [{"type": "text", "text": "Artboard duplicated."}]}
