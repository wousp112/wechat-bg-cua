#!/bin/sh
# Save or restore the whole macOS clipboard (every type, not only text).
# Usage: sh wx_clip.sh save <dir>    then    sh wx_clip.sh restore <dir>
# Uses stock osascript (JavaScript for Automation). No extra installs.
set -e
MODE="$1"; DIR="$2"
[ -n "$MODE" ] && [ -n "$DIR" ] || { echo "usage: wx_clip.sh save|restore <dir>"; exit 2; }
mkdir -p "$DIR"
osascript -l JavaScript - "$MODE" "$DIR" <<'JS'
ObjC.import("AppKit");
function run(argv) {
  var mode = argv[0], dir = argv[1];
  var pb = $.NSPasteboard.generalPasteboard;
  var fm = $.NSFileManager.defaultManager;
  if (mode === "save") {
    var items = pb.pasteboardItems, out = [];
    for (var i = 0; i < items.count; i++) {
      var it = items.objectAtIndex(i), types = it.types, t = [];
      for (var j = 0; j < types.count; j++) {
        var ty = types.objectAtIndex(j).js, d = it.dataForType(ty);
        if (d.isNil()) continue;
        var f = dir + "/item" + i + "_" + j + ".bin";
        d.writeToFileAtomically(f, true);
        t.push({type: ty, file: f});
      }
      out.push(t);
    }
    $.NSString.alloc.initWithUTF8String(JSON.stringify(out))
      .writeToFileAtomicallyEncodingError(dir + "/index.json", true, $.NSUTF8StringEncoding, null);
    return "saved " + out.length + " item(s)";
  }
  var idx = JSON.parse($.NSString.stringWithContentsOfFileEncodingError(dir + "/index.json", $.NSUTF8StringEncoding, null).js);
  var arr = $.NSMutableArray.array;
  idx.forEach(function (t) {
    var item = $.NSPasteboardItem.alloc.init;
    t.forEach(function (e) { item.setDataForType($.NSData.dataWithContentsOfFile(e.file), e.type); });
    arr.addObject(item);
  });
  pb.clearContents;
  pb.writeObjects(arr);
  return "restored " + idx.length + " item(s)";
}
JS
