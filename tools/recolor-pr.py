#!/usr/bin/env python3
"""Set the color of the graphics of Weasis presentation states to cyan, the color of their layer.

The measurements drawn by command in Weasis 5 are written in yellow, in the standard line styles and
in the compressed model of Weasis, the private element (7107,7001). Both are changed; the rest of
the file is not. Usage: recolor-pr.py <file>...
"""
import gzip
import struct
import sys

YELLOW = struct.pack("<3H", 63658, 27358, 57178)
CYAN = struct.pack("<3H", 59712, 20540, 29261)
MODEL_TAG = struct.pack("<2H", 0x7107, 0x7001)


def recolor_model(pack):
    """One gzip XML, or the pack of several images: 'WPM1', number of entries, then for each its key
    and its gzip XML with their sizes."""
    if pack[:2] == b"\x1f\x8b":
        xml = gzip.decompress(pack)
        result = gzip.compress(xml.replace(b'"ffffff00"', b'"ff00ffff"'), mtime=0)
        return result + b"\0" * (len(result) % 2), xml.count(b'"ffffff00"')
    if pack[:4] != b"WPM1":
        raise ValueError("unknown model format")
    count, pos, out, changed = struct.unpack_from(">I", pack, 4)[0], 8, [pack[:8]], 0
    for _ in range(count):
        size = struct.unpack_from(">H", pack, pos)[0]
        key = pack[pos : pos + 2 + size]
        pos += 2 + size
        size = struct.unpack_from(">I", pack, pos)[0]
        xml = gzip.decompress(pack[pos + 4 : pos + 4 + size])
        pos += 4 + size
        changed += xml.count(b'"ffffff00"')
        data = gzip.compress(xml.replace(b'"ffffff00"', b'"ff00ffff"'), mtime=0)
        out += [key, struct.pack(">I", len(data)), data]
    result = b"".join(out)
    return result + b"\0" * (len(result) % 2), changed


for path in sys.argv[1:]:
    with open(path, "rb") as f:
        data = f.read()
    at = data.rindex(MODEL_TAG)  # the last element, implicit VR
    size = struct.unpack_from("<I", data, at + 4)[0]
    if at + 8 + size != len(data):
        raise ValueError(path + ": the model is not the last element")
    model, changed = recolor_model(data[at + 8 :])
    head = data[:at]
    print(path, head.count(YELLOW), "styles,", changed, "colors of the model")
    with open(path, "wb") as f:
        f.write(head.replace(YELLOW, CYAN) + MODEL_TAG + struct.pack("<I", len(model)) + model)
