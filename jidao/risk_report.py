"""Risk report: pages whose rendered text could overflow its box."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck import load_content, count_lines  # noqa: E402

content = load_content()
rows = []
for page, r in sorted(content.items()):
    if r.get("light"):
        continue
    # explain column
    lw = 4.72 * 72 - 4
    avail = (6.02 - (1.02 + 0.44 + 0.22) - 0.38) * 72
    h = sum(count_lines(t, lw, 15.5) * 15.5 * 1.32 for t in r["explain"])
    rows.append((page, "explain@15.5", h / avail))
    # points column
    ph = 0.0
    for pt in r["points"][:4]:
        ph += 12 * 1.15 + count_lines(pt.get("say", ""), 4.16 * 72 - 20, 11) * 11 * 1.22
    rows.append((page, "points", ph / ((6.02 - 1.68) * 72)))
    # quiz slide
    rest = r["quiz"][1:] or r["quiz"][:1]
    for size in (15.0, 14.5, 14.0, 13.5, 13.0, 12.5, 12.0, 11.5, 11.0, 10.5):
        h = sum(count_lines(q["q"], 9.0 * 72, size + 0.5) * (size + 0.5) * 1.3 +
                sum(count_lines(o, 8.4 * 72, size - 0.5) * (size - 0.5) * 1.25
                    for o in (q.get("options") or []))
                for q in rest)
        if h * 1.06 <= (5.1 - 0.1) * 72:
            break
    rows.append((page, "quiz@%.1f" % size, h * 1.3 / ((7.02 - 0.55 - 1.1) * 72)))

worst = sorted(rows, key=lambda x: -x[2])[:14]
for page, kind, ratio in worst:
    print("p%-3d %-16s %.2f" % (page, kind, ratio))
