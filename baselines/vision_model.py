#!/usr/bin/env python3
"""Ask an open vision-language model for the fields of every page, straight from the picture: no OCR, no rules.

    pip install mlx-vlm                                  # Apple silicon; the model runs on this machine
    python baselines/vision_model.py MODEL data/test baselines/predictions/NAME.jsonl

MODEL is a folder or a Hugging Face name, such as mlx-community/Qwen3-VL-8B-Instruct-4bit. Every page gets the same
prompt: the five documents and the names of their fields. The model is not told which document it sees, what the
labels look like, or that there are several layouts. Greedy decoding, one answer per page, nothing retried. An answer
that is not JSON counts as empty. The runner adds to a file that exists and skips the pages already in it.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from docbench.schema import TYPE_FIELDS  # noqa: E402

PROMPT = "\n".join(
    ["This is a specimen of a housing document from the UAE, in English, Arabic or both. It is one of these five, with "
     "these fields:", ""]
    + ["%s: %s" % (t, ", ".join(keys)) for t, keys in TYPE_FIELDS.items()]
    + ["", "Decide which document it is and read its fields. Answer with one JSON object and nothing else:",
       '{"doc_type": "...", "fields": {"field name": "value"}}',
       "Copy each value as printed on the page, without its label. Where a value is printed in two languages, give the "
       "English one. Leave out a field that is not on the page."])


def parse(answer):
    """(doc_type, fields) from the model's answer; empty when it is not JSON."""
    m = re.search(r"\{.*\}", answer, re.S)
    try:
        got = json.loads(m.group(0)) if m else {}
    except ValueError:
        got = {}
    fields = got.get("fields") if isinstance(got, dict) else None
    if not isinstance(fields, dict):
        return None, {}
    return got.get("doc_type"), {k: str(v) for k, v in fields.items() if v not in (None, "", [], {})}


def main(argv):
    from mlx_vlm import generate, load
    from mlx_vlm.prompt_utils import apply_chat_template
    name, folder, out = argv[1:4]
    limit = int(argv[4]) if len(argv) > 4 else None
    with open(os.path.join(folder, "metadata.jsonl"), encoding="utf-8") as f:
        rows = [json.loads(l) for l in f if l.strip()]
    done = set()
    if os.path.exists(out):
        with open(out, encoding="utf-8") as f:
            done = {json.loads(l)["id"] for l in f if l.strip()}
    model, processor = load(name)
    prompt = apply_chat_template(processor, model.config, PROMPT, num_images=1)
    todo = [r for r in rows if r["id"] not in done][:limit]
    with open(out, "a", encoding="utf-8") as f:
        for i, r in enumerate(todo):
            res = generate(model, processor, prompt, image=[os.path.join(folder, r["file_name"])],
                           max_tokens=1200, temperature=0.0, verbose=False)
            doc_type, fields = parse(getattr(res, "text", res))
            f.write(json.dumps({"id": r["id"], "doc_type": doc_type, "fields": fields}, ensure_ascii=False) + "\n")
            f.flush()
            if i % 20 == 0:
                print(i, "of", len(todo), flush=True)


if __name__ == "__main__":
    main(sys.argv)
