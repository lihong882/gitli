# -*- coding: utf-8 -*-
"""最小 asar 打包/解包器（纯标准库）。

asar 布局：
    UInt32  4
    UInt32  header_size       ( = 8 + json 区长度 )
    UInt32  json_json_size    ( json 区长度，含补零到 4 的倍数 )
    UInt32  json_len          ( json 实际长度 )
    json 字节 + 补零
    各文件数据依次排列（每个文件起点对齐到 4 字节）
"""
import io
import json
import os
import struct
import sys


def pack(src_dir, out_file):
    entries = {}

    def walk(dir_path, node):
        for name in sorted(os.listdir(dir_path)):
            full = os.path.join(dir_path, name)
            if os.path.isdir(full):
                child = {}
                node[name] = {"files": child}
                walk(full, child)
            else:
                node[name] = {"size": os.path.getsize(full), "path": full}

    walk(src_dir, entries)

    # 计算偏移（对齐到 4）
    blobs = []

    def assign(node):
        for name, info in node.items():
            if "files" in info:
                assign(info["files"])
            else:
                offset = sum(len(b) for b in blobs)
                pad = (4 - offset % 4) % 4
                if pad:
                    blobs.append(b"\0" * pad)
                    offset += pad
                info["offset"] = str(offset)
                with open(info.pop("path"), "rb") as f:
                    blobs.append(f.read())

    assign(entries)

    json_raw = json.dumps({"files": entries}, ensure_ascii=False,
                          separators=(",", ":")).encode("utf-8")
    pad = (4 - len(json_raw) % 4) % 4
    json_padded = json_raw + b"\0" * pad
    header_size = 8 + len(json_padded)
    with open(out_file, "wb") as f:
        f.write(struct.pack("<4I", 4, header_size, len(json_padded), len(json_raw)))
        f.write(json_padded)
        for b in blobs:
            f.write(b)
    return out_file


def unpack(asar, out_dir):
    with open(asar, "rb") as f:
        data = f.read()
    a, header_size, _json_size, json_len = struct.unpack("<4I", data[:16])
    if a != 4:
        raise ValueError("不是 asar")
    header = json.loads(data[16:16 + json_len].decode("utf-8"))
    base = 8 + header_size

    def walk(node, cur):
        for name, info in node.get("files", {}).items():
            if "files" in info:
                d = os.path.join(cur, name)
                os.makedirs(d, exist_ok=True)
                walk(info, d)
            else:
                off, size = int(info["offset"]), info["size"]
                with open(os.path.join(cur, name), "wb") as g:
                    g.write(data[base + off: base + off + size])

    os.makedirs(out_dir, exist_ok=True)
    walk(header, out_dir)


if __name__ == "__main__":
    if sys.argv[1] == "pack":
        print(pack(sys.argv[2], sys.argv[3]))
    else:
        unpack(sys.argv[2], sys.argv[3])
        print("ok")
