#!/usr/bin/env python3
"""Step 1 of the build: write one HTML page and one record for each planned document.

    python tools/generate.py OUT_DIR [--only ID,ID]

OUT_DIR gets html/<id>.html and records.jsonl. Rendering to images is step 2 (tools/render.mjs).
"""
import datetime
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from docbench import html, invent  # noqa: E402


def plain(o):
    if isinstance(o, datetime.date):
        return o.isoformat()
    raise TypeError(o)


def main(argv):
    out = argv[1]
    only = set(argv[3].split(",")) if len(argv) > 3 and argv[2] == "--only" else None
    os.makedirs(os.path.join(out, "html"), exist_ok=True)
    fonts = "file://" + os.path.join(ROOT, "fonts")
    lines = []
    for doc in invent.plan():
        if only and doc["id"] not in only:
            continue
        rec = invent.record(doc)
        with open(os.path.join(out, "html", doc["id"] + ".html"), "w", encoding="utf-8") as f:
            f.write(html.page(rec, fonts))
        row = {k: rec[k] for k in ("id", "doc_type", "layout", "language", "condition", "split", "checks")}
        row["fields"] = invent.truth(rec)
        lines.append(json.dumps(row, ensure_ascii=False, sort_keys=True, default=plain))
    with open(os.path.join(out, "records.jsonl"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("%d documents" % len(lines))


if __name__ == "__main__":
    main(sys.argv)
