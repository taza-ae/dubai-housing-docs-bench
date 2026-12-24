#!/usr/bin/env python3
"""img/samples.webp: one document in each layout, taken from the dataset as it is. Needs Pillow."""
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WANT = [("A", "tenancy_contract", "bi", "scan"), ("B", "utility_bill", "ar", "photo"),
        ("C", "service_charge_notice", "bi", "scan"), ("D", "rent_receipt", "bi", "photo")]
W, H, GAP = 460, 640, 24


def main():
    with open(os.path.join(ROOT, "data", "test", "metadata.jsonl"), encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    sheet = Image.new("RGB", (4 * W + 5 * GAP, H + 2 * GAP), (232, 236, 238))
    for n, want in enumerate(WANT):
        r = next(r for r in rows if (r["layout"], r["doc_type"], r["language"], r["condition"]) == want)
        im = Image.open(os.path.join(ROOT, "data", "test", r["file_name"])).convert("RGB")
        im.thumbnail((W, H), Image.LANCZOS)
        sheet.paste(im, (GAP + n * (W + GAP) + (W - im.width) // 2, GAP + (H - im.height) // 2))
        print(r["id"], im.size)
    sheet.save(os.path.join(ROOT, "img", "samples.webp"), quality=88, method=6)


if __name__ == "__main__":
    main()
