# -*- coding: utf-8 -*-
"""读回 exercises.json 并逐项校验。"""

import json
import re

P = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\jidao\exercises.json"

with open(P, encoding="utf-8") as f:
    d = json.load(f)

parts = d["parts"]
assert isinstance(parts, list), "parts 不是列表"
assert len(parts) == 2, "parts 长度不是 2：%d" % len(parts)

expected = [[1, 2, 3, 4, 5, 6], [7, 8, 9, 10, 11, 12]]
for gi, grp in enumerate(parts):
    assert len(grp) == 6, "第%d组题数不是 6：%d" % (gi + 1, len(grp))
    ns = [it["n"] for it in grp]
    assert ns == expected[gi], "第%d组 n 不连续：%s" % (gi + 1, ns)
    kinds = [it["type"] for it in grp]
    assert kinds.count("choice") == 4, "第%d组单选不是 4 题" % (gi + 1)
    assert kinds.count("fill") == 2, "第%d组填空不是 2 题" % (gi + 1)
    for it in grp:
        for k in ("n", "type", "q", "options", "answer", "why"):
            assert k in it, "第%d题缺字段 %s" % (it["n"], k)
        assert it["q"].strip(), "第%d题题干为空" % it["n"]
        assert it["answer"].strip(), "第%d题答案为空" % it["n"]
        assert it["why"].strip(), "第%d题解析为空" % it["n"]
        assert it["type"] in ("choice", "fill"), "第%d题 type 非法" % it["n"]
        if it["type"] == "choice":
            assert len(it["options"]) == 4, "第%d题选项不是 4 个" % it["n"]
            assert re.fullmatch(r"[A-D]", it["answer"]), "第%d题答案不在 A-D" % it["n"]
            for i, opt in enumerate(it["options"]):
                assert opt.startswith("ABCD"[i] + ". "), "第%d题选项前缀错：%s" % (it["n"], opt)
        else:
            assert it["options"] == [], "第%d题填空的 options 应为空" % it["n"]
            assert "____" in it["q"], "第%d题填空缺少 ____ 占位" % it["n"]

print("OK  parts=%d  每题字段完整" % len(parts))
for gi, grp in enumerate(parts):
    for it in grp:
        print("%2d  %-6s  %s" % (it["n"], it["type"], it["q"][:40] + "…"))
