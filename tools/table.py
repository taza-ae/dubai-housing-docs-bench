#!/usr/bin/env python3
"""data/documents.csv: one row per document, for people who do not want JSON lines.

    python tools/table.py            write it
    python tools/table.py --check    fail if the file on disk differs
"""
import csv
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from docbench.schema import F  # noqa: E402


def build():
    head = ["id", "file_name", "split", "doc_type", "language", "layout", "condition", "width", "height",
            "words_agree_with_figures"]
    rows, fields = [], []
    for split in ("train", "validation", "test"):
        with open(os.path.join(ROOT, "data", split, "metadata.jsonl"), encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                truth = json.loads(r["ground_truth"])
                fields.append(set(truth))
                row = {k: r.get(k) for k in head}
                row["split"] = split
                row["words_agree_with_figures"] = {None: "", True: "yes", False: "no"}[r["words_agree_with_figures"]]
                row.update({k: v["value"] for k, v in truth.items()})
                rows.append(row)
    used = [k for k in F if any(k in s for s in fields)]
    out = io.StringIO()
    w = csv.DictWriter(out, head + used, lineterminator="\n", restval="")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


if __name__ == "__main__":
    path = os.path.join(ROOT, "data", "documents.csv")
    text = build()
    if "--check" in sys.argv:
        with open(path, encoding="utf-8", newline="") as f:
            sys.exit(0 if f.read() == text else "data/documents.csv is not what the metadata gives")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print(text.count("\n") - 1, "rows")
