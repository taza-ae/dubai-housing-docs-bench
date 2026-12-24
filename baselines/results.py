#!/usr/bin/env python3
"""Score the saved predictions and write results/: baselines.csv, RESULTS.md and two charts.

    python baselines/results.py            write them
    python baselines/results.py --check    fail if the published numbers differ from what the predictions give
"""
import csv
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from docbench import score  # noqa: E402

SYSTEMS = [  # file, name, short note
    ("qwen3-vl-8b", "Qwen3-VL 8B, no rules", "Qwen3-VL-8B-Instruct in 4 bits (mlx-community), mlx-vlm 0.8.6: an open vision model that is "
     "given the picture and the names of the fields, and nothing else; prompt in `baselines/vision_model.py`"),
    ("oracle", "Perfect text + rules", "the page's own text instead of OCR: what the rules could reach"),
    ("tesseract", "Tesseract + rules", "tesseract.js 7.0.0, eng and ara models"),
    ("easyocr", "EasyOCR + rules", "easyocr 1.7.2, ar and en"),
    ("rapidocr", "RapidOCR + rules", "rapidocr-onnxruntime 1.4.4, default models, no Arabic"),
]
COLUMNS = ["system", "f1", "precision", "recall", "soft_f1", "seen_layouts_f1", "new_layout_f1", "scan_f1", "photo_f1",
           "english_f1", "bilingual_f1", "arabic_f1", "latin_words_f1", "arabic_words_f1"]

# these five are measured on layouts A to C, so that layout D does not blur the comparison
SEEN_ONLY = [("condition", "scan"), ("condition", "photo"), ("language", "en"), ("language", "bi"), ("language", "ar")]


def f1_of(truth, preds, keep):
    part = {i: t for i, t in truth.items() if keep(t)}
    return score.score(part, {i: p for i, p in preds.items() if i in part})["overall"]["f1"]


def compute():
    truth = score.load_truth(os.path.join(ROOT, "data"), "test")
    rows = []
    for name, label, _ in SYSTEMS:
        path = os.path.join(ROOT, "baselines", "predictions", name + ".jsonl")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            preds = {r["id"]: r for r in map(json.loads, f)}
        s = score.score(truth, preds)
        o, by = s["overall"], s["by"]
        rows.append([label, o["f1"], o["precision"], o["recall"], o["soft_f1"],
                     f1_of(truth, preds, lambda t: t["layout"] != "D"), by["layout"]["D"]["f1"],
                     *[f1_of(truth, preds, lambda t: t["layout"] != "D" and t[dim] == v) for dim, v in SEEN_ONLY],
                     o.get("text_f1_latin"), o.get("text_f1_arabic")])
    return rows


def csv_text(rows):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(COLUMNS)
    for r in rows:
        w.writerow([r[0]] + ["" if x is None else "%.3f" % x for x in r[1:]])
    return out.getvalue()


def md_text(rows):
    lines = ["# Baseline results", "",
             "Test split, 240 documents. Written by `baselines/results.py` from the files in `baselines/predictions/`.", "",
             "| System | Layouts A to C | Layout D (new) | Scans | Photos | English | Two languages | Arabic | All pages | Precision | Recall |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append("| %s | **%.3f** | **%.3f** | %s |" % (r[0], r[5], r[6], " | ".join("%.3f" % x for x in tuple(r[7:12]) + (r[1], r[2], r[3]))))
    lines += ["", "Field F1. Scans, photos and the three language columns are measured on layouts A to C; all pages, precision and "
              "recall on the 240 pages, of which 150 are layout D.", "", "Reading alone, as an F1 over the words of the page:", "", "| System | Latin words | Arabic words |", "|---|---|---|"]
    lines += ["| %s | %.3f | %.3f |" % (r[0], r[12], r[13]) for r in rows if r[12] is not None]
    lines += ["", "What was run:", ""]
    lines += ["- **%s**: %s" % (label, note) for name, label, note in SYSTEMS if label in {r[0] for r in rows}]
    return "\n".join(lines) + "\n"


def readme_text(old, rows):
    """The results table and the numbers quoted in the README."""
    table = ["| Who read the page | Layouts A to C | Layout D (new) | Scans, A to C | Photos, A to C | All pages |", "|---|---|---|---|---|---|"]
    table += ["| %s | **%.2f** | **%.2f** | %.2f | %.2f | %.2f |" % (r[0], r[5], r[6], r[7], r[8], r[1]) for r in rows]
    table += ["", "Field F1 on the 240 test pages, 150 of them in layout D; 1 is every field right. More columns: `results/RESULTS.md`."]
    a, b = "<!--results-->", "<!--/results-->"
    return old[:old.index(a) + len(a)] + "\n" + "\n".join(table) + "\n" + old[old.index(b):]


def chart(rows, dark):
    ink, soft, grid, bg = ("#f2f6f8", "#a9c0cc", "#2b4657", "#0b2536") if dark else ("#0b334f", "#5b7280", "#e3e6e4", "#ffffff")
    seen, new = ("#4fb3bf", "#f0764d") if dark else ("#1d7c8c", "#d9502a")
    left, right, top, step = 250, 860, 116, 74
    height = top + step * len(rows) + 58
    x = lambda v: left + v * (right - left)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 %d" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" role="img" '
         'aria-label="Field F1 of each baseline on layouts it has seen and on the layout it has not">' % height,
         '<rect width="960" height="%d" rx="14" fill="%s"/>' % (height, bg),
         '<text x="32" y="42" font-size="22" font-weight="700" fill="%s">A new layout breaks the rules, not the model that sees the page</text>' % ink,
         '<circle cx="40" cy="70" r="7" fill="%s"/><text x="54" y="75" font-size="15" fill="%s">layouts A, B and C</text>' % (seen, ink),
         '<circle cx="206" cy="70" r="7" fill="%s"/><text x="220" y="75" font-size="15" fill="%s">layout D, only in the test split</text>' % (new, ink)]
    for t in (0, .25, .5, .75, 1):
        o.append('<line x1="%.0f" x2="%.0f" y1="%d" y2="%d" stroke="%s"/>' % (x(t), x(t), top - 14, height - 48, grid))
        o.append('<text x="%.0f" y="%d" font-size="13" text-anchor="middle" fill="%s">%s</text>' % (x(t), height - 28, soft, ("%.2f" % t).rstrip("0").rstrip(".") if t else "0"))
    for n, r in enumerate(rows):
        y = top + n * step + 18
        o.append('<text x="32" y="%d" font-size="16" font-weight="600" fill="%s">%s</text>' % (y + 6, ink, r[0]))
        a, b = r[5], r[6]
        o.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s" stroke-width="4" stroke-linecap="round"/>' % (x(b), x(a), y, y, grid))
        for v, c in ((b, new), (a, seen)):
            o.append('<circle cx="%.1f" cy="%d" r="10" fill="%s"/>' % (x(v), y, c))
        push = max(0, 44 - abs(x(a) - x(b))) / 2 * (1 if a >= b else -1)  # two close dots: keep their figures apart
        o.append('<text x="%.1f" y="%d" font-size="14" text-anchor="middle" fill="%s">%.2f</text>' % (x(a) + push, y + 30, ink, a))
        o.append('<text x="%.1f" y="%d" font-size="14" text-anchor="middle" fill="%s">%.2f</text>' % (x(b) - push, y + 30, ink, b))
    o.append('<text x="928" y="%d" font-size="13" text-anchor="end" fill="%s">Field F1, test split · taza.ae</text></svg>' % (42, soft))
    return "\n".join(o) + "\n"


def main():
    rows = compute()
    files = {"baselines.csv": csv_text(rows), "RESULTS.md": md_text(rows),
             "baselines.svg": chart(rows, False), "baselines-dark.svg": chart(rows, True)}
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
        files["../README.md"] = readme_text(f.read(), rows)
    card = "../.github/editions/dubai-housing-docs-bench/card.md"
    with open(os.path.join(ROOT, "results", card), encoding="utf-8") as f:
        files[card] = readme_text(f.read(), rows)
    bad = []
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    for name, text in files.items():
        path = os.path.join(ROOT, "results", name)
        if "--check" in sys.argv:
            with open(path, encoding="utf-8") as f:
                if f.read() != text:
                    bad.append(name)
        else:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
    if bad:
        sys.exit("not what the predictions give: " + ", ".join(bad))
    print(files["baselines.csv"])


if __name__ == "__main__":
    main()
