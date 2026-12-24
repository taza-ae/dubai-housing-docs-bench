#!/usr/bin/env python3
"""Read every image of a split with RapidOCR or EasyOCR and write the text line by line.

    python baselines/ocr_python.py rapidocr data/test baselines/predictions/rapidocr.text.jsonl
    python baselines/ocr_python.py easyocr  data/test baselines/predictions/easyocr.text.jsonl

RapidOCR runs its default PP-OCR models (Chinese and English; they have no Arabic). EasyOCR runs with the
languages ar and en. Boxes are grouped into lines by their vertical centre.
"""
import json
import os
import sys


def to_lines(items):
    """items: [(x_left, y_centre, height, text)] -> text with one line per row of boxes."""
    items = sorted(items, key=lambda t: (t[1], t[0]))
    lines, current, y = [], [], None
    for x, yc, h, text in items:
        if y is not None and abs(yc - y) > 0.6 * h:
            lines.append(current); current = []
        current.append((x, text)); y = yc if not current[:-1] else y
    if current:
        lines.append(current)
    return "\n".join(" ".join(t for _, t in sorted(line)) for line in lines)


def main(argv):
    engine, folder, out = argv[1:4]
    rows = [json.loads(l) for l in open(os.path.join(folder, "metadata.jsonl"), encoding="utf-8") if l.strip()]
    done = set()
    if os.path.exists(out):
        done = {json.loads(l)["id"] for l in open(out, encoding="utf-8") if l.strip()}
    if engine == "rapidocr":
        from rapidocr_onnxruntime import RapidOCR
        ocr = RapidOCR()

        def read(path):
            result, _ = ocr(path)
            return [(min(p[0] for p in box), sum(p[1] for p in box) / 4.0,
                     max(p[1] for p in box) - min(p[1] for p in box), text) for box, text, _ in (result or [])]
    else:
        import easyocr
        reader = easyocr.Reader(["ar", "en"], gpu=True, verbose=False)   # falls back to the processor

        def read(path):
            return [(min(p[0] for p in box), sum(p[1] for p in box) / 4.0,
                     max(p[1] for p in box) - min(p[1] for p in box), text) for box, text, _ in reader.readtext(path, batch_size=16)]
    with open(out, "a", encoding="utf-8") as f:
        for i, r in enumerate(rows):
            if r["id"] in done:
                continue
            f.write(json.dumps({"id": r["id"], "text": to_lines(read(os.path.join(folder, r["file_name"])))},
                               ensure_ascii=False) + "\n")
            f.flush()
            if i % 20 == 0:
                print(i, flush=True)


if __name__ == "__main__":
    main(sys.argv)
