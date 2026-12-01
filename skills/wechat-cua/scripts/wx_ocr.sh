#!/bin/sh
# OCR a screenshot with the macOS Vision framework (stock osascript, no installs).
# Usage: sh wx_ocr.sh <image.png> [x1 y1 x2 y2]
# Prints one line per text block, top to bottom: "y x  text" in image pixels.
# Optional crop box (image pixels) keeps only blocks whose centre is inside it,
# e.g. the chat area, so the session list is not mixed in.
[ -f "$1" ] || { echo "usage: wx_ocr.sh <image.png> [x1 y1 x2 y2]"; exit 2; }
osascript -l JavaScript - "$@" <<'JS'
ObjC.import("Vision"); ObjC.import("AppKit");
function run(argv) {
  var url = $.NSURL.fileURLWithPath(argv[0]);
  var img = $.NSImage.alloc.initWithContentsOfURL(url);
  var rep = $.NSBitmapImageRep.imageRepWithData(img.TIFFRepresentation);
  var W = rep.pixelsWide, H = rep.pixelsHigh;
  var box = argv.length >= 5 ? argv.slice(1, 5).map(Number) : [0, 0, W, H];
  var req = $.VNRecognizeTextRequest.alloc.init;
  req.recognitionLevel = 0;                       // accurate
  req.usesLanguageCorrection = true;
  req.recognitionLanguages = $(["zh-Hans", "en-US"]);
  var h = $.VNImageRequestHandler.alloc.initWithURLOptions(url, $({}));
  if (!h.performRequestsError($([req]), null)) return "ocr failed";
  var res = req.results, rows = [];
  for (var i = 0; i < res.count; i++) {
    var o = res.objectAtIndex(i), bb = o.boundingBox;
    var x = bb.origin.x * W, y = (1 - bb.origin.y - bb.size.height) * H;
    var cx = x + bb.size.width * W / 2, cy = y + bb.size.height * H / 2;
    if (cx < box[0] || cx > box[2] || cy < box[1] || cy > box[3]) continue;
    rows.push([Math.round(y), Math.round(x), o.topCandidates(1).objectAtIndex(0).string.js]);
  }
  rows.sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
  return rows.map(function (r) { return r[0] + " " + r[1] + "  " + r[2]; }).join("\n");
}
JS
