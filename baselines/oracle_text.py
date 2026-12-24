#!/usr/bin/env python3
"""The page's own text in place of OCR output: python baselines/oracle_text.py data/test OUT.jsonl"""
import json
import os
import sys

with open(os.path.join(sys.argv[1], "metadata.jsonl"), encoding="utf-8") as f, open(sys.argv[2], "w", encoding="utf-8") as out:
    for line in f:
        r = json.loads(line)
        out.write(json.dumps({"id": r["id"], "text": r["text"]}, ensure_ascii=False) + "\n")
