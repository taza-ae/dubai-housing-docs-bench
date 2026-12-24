#!/usr/bin/env python3
"""Step 3 of the build: turn the rendered pages into the dataset.

    python tools/assemble.py WORK_DIR [DATA_DIR]

A WORK_DIR with only some of the documents (generate.py --only) replaces those and keeps the other rows.

Reads WORK_DIR/records.jsonl, clean/<id>.png and dom/<id>.json; writes DATA_DIR/<split>/<id>.jpg and
DATA_DIR/<split>/metadata.jsonl (one line per image, the layout Hugging Face reads as an image folder).

"scan" pages get a small skew, sensor noise and JPEG compression. "photo" pages are laid on a desk, warped as a
phone camera at an angle would see them, unevenly lit, slightly out of focus and compressed harder. The field
boxes are moved by the same transform. Needs Pillow and numpy.
"""
import io
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

SEED = 20261223
DESKS = [(124, 92, 66), (92, 98, 104), (38, 62, 74), (196, 188, 172), (70, 54, 44)]


def homography(src, dst):
    a, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    h = np.linalg.solve(np.array(a, dtype=float), np.array(b, dtype=float))
    return np.append(h, 1.0).reshape(3, 3)


def move_box(h, box):
    x0, y0, x1, y1 = box
    pts = np.array([[x0, y0, 1], [x1, y0, 1], [x1, y1, 1], [x0, y1, 1]], dtype=float).T
    q = h @ pts
    q = q[:2] / q[2]
    return [int(round(q[0].min())), int(round(q[1].min())), int(round(q[0].max())), int(round(q[1].max()))]


def warp(page, rng, strength, margin, desk):
    w, h = page.size
    m = int(w * margin)
    W, H = w + 2 * m, h + 2 * m
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    j = w * strength
    dst = [(m + rng.uniform(-j, j), m + rng.uniform(-j, j)), (m + w + rng.uniform(-j, j), m + rng.uniform(-j, j)),
           (m + w + rng.uniform(-j, j), m + h + rng.uniform(-j, j)), (m + rng.uniform(-j, j), m + h + rng.uniform(-j, j))]
    fwd = homography(src, dst)
    back = np.linalg.inv(fwd)
    back = back / back[2, 2]
    warped = page.convert("RGBA").transform((W, H), Image.PERSPECTIVE, tuple(back.flatten()[:8]), Image.BICUBIC)
    base = Image.new("RGBA", (W, H), desk + (255,))
    base.alpha_composite(warped)
    return base.convert("RGB"), fwd


def light(img, rng, depth):
    a = np.asarray(img, dtype=np.float32)
    h, w = a.shape[:2]
    ang = rng.uniform(0, 2 * np.pi)
    yy, xx = np.mgrid[0:h, 0:w]
    g = (xx / w - 0.5) * np.cos(ang) + (yy / h - 0.5) * np.sin(ang)
    a *= (1.0 - depth * (g + 0.5))[..., None]
    return a


def finish(a, rng, noise, blur, quality):
    a = a + rng.normal(0, noise, a.shape)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if blur:
        img = img.filter(ImageFilter.GaussianBlur(blur))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality, optimize=True)
    return buf.getvalue(), img.size


def degrade(page, condition, rng):
    if condition == "photo":
        img, fwd = warp(page, rng, 0.022, 0.05, DESKS[rng.integers(len(DESKS))])
        a = light(img, rng, rng.uniform(0.12, 0.3))
        data, size = finish(a, rng, rng.uniform(3, 6), rng.uniform(0.5, 1.1), int(rng.integers(58, 76)))
    else:
        img, fwd = warp(page, rng, 0.003, 0.0, (255, 255, 255))
        a = light(img, rng, rng.uniform(0.0, 0.04))
        data, size = finish(a, rng, rng.uniform(1, 2.5), 0, int(rng.integers(82, 90)))
    return data, size, fwd


def write_if_changed(path, data):
    if os.path.exists(path) and open(path, "rb").read() == data:
        return
    with open(path, "wb") as f:
        f.write(data)


def main(argv):
    work = argv[1]
    data_dir = argv[2] if len(argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    meta = {}
    for line in open(os.path.join(work, "records.jsonl"), encoding="utf-8"):
        rec = json.loads(line)
        dom = json.load(open(os.path.join(work, "dom", rec["id"] + ".json"), encoding="utf-8"))
        page = Image.open(os.path.join(work, "clean", rec["id"] + ".png")).convert("RGB")
        rng = np.random.default_rng([SEED] + [ord(c) for c in rec["id"]])
        data, size, fwd = degrade(page, rec["condition"], rng)
        out_dir = os.path.join(data_dir, rec["split"])
        os.makedirs(out_dir, exist_ok=True)
        write_if_changed(os.path.join(out_dir, rec["id"] + ".jpg"), data)
        boxes = [{"field": b["field"], "lang": b["lang"], "text": b["text"], "box": move_box(fwd, b["box"])}
                 for b in dom["boxes"]]
        text = "\n".join(" ".join(l.split()) for l in dom["text"].splitlines() if l.strip())
        meta.setdefault(rec["split"], []).append({
            "file_name": rec["id"] + ".jpg", "id": rec["id"], "doc_type": rec["doc_type"],
            "language": rec["language"], "layout": rec["layout"], "condition": rec["condition"],
            "width": size[0], "height": size[1],
            "ground_truth": json.dumps(rec["fields"], ensure_ascii=False, sort_keys=True),
            "words_agree_with_figures": rec["checks"].get("words_agree_with_figures"),
            "text": text, "boxes": json.dumps(boxes, ensure_ascii=False),
        })
    for split, rows in meta.items():
        path = os.path.join(data_dir, split, "metadata.jsonl")
        if os.path.exists(path):
            new = {r["id"] for r in rows}
            rows += [r for r in map(json.loads, open(path, encoding="utf-8")) if r["id"] not in new]
        rows.sort(key=lambda r: r["id"])
        body = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
        write_if_changed(path, body)
        print(split, len(rows))


if __name__ == "__main__":
    main(sys.argv)
