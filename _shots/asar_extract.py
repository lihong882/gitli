# -*- coding: utf-8 -*-
"""把 Electron 的 app.asar 解出来（纯 Python，不装依赖）。"""
import json
import os
import struct
import sys


def read_asar(path, out_dir):
    with open(path, "rb") as f:
        data = f.read()
    (a, header_size, json_size, json_len) = struct.unpack("<4I", data[:16])
    if a != 4:
        raise ValueError("不是 asar 文件")
    header = json.loads(data[16:16 + json_len].decode("utf-8"))
    base = 8 + header_size

    def walk(node, cur):
        for name, info in node.get("files", {}).items():
            if "files" in info:
                d = os.path.join(cur, name)
                os.makedirs(d, exist_ok=True)
                walk(info, d)
            else:
                off = int(info["offset"])
                size = info["size"]
                with open(os.path.join(cur, name), "wb") as g:
                    g.write(data[base + off: base + off + size])

    os.makedirs(out_dir, exist_ok=True)
    walk(header, out_dir)


if __name__ == "__main__":
    src = sys.argv[1]
    dst = sys.argv[2]
    read_asar(src, dst)
    total = 0
    for root, _dirs, files in os.walk(dst):
        for f in files:
            total += 1
    print("解出文件数:", total, "->", dst)
