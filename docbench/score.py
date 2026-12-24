"""Score predictions against the ground truth.

    python -m docbench.score predictions.jsonl [--split test] [--data data] [--json out.json]

A predictions file has one JSON object per line:
    {"id": "rr-0007", "fields": {"receipt_number": "SP-RC-104482", "amount": "21,250.00", ...}, "text": "..."}
"fields" is scored for extraction; "text" (optional) is scored as reading. Unknown ids are an error; ids of the
split that are missing from the file count as empty predictions.

Field score: a field is right when its value equals the ground truth after normalising for its kind (see
docbench/normalize.py); for names, phrases and amounts in words either language on the document is accepted.
Precision, recall and F1 are micro-averaged over fields. "Soft" F1 also accepts names, phrases and amounts in
words that are at least 80% similar, which separates a wrong field from a nearly-read one.

Reading score: F1 over the words of the page, as multisets, for Latin-script and Arabic-script words separately.
"""
import argparse
import collections
import difflib
import json
import os
import sys

from . import normalize

SOFT_KINDS = ("name", "text", "words")


def load_truth(data_dir, split):
    path = os.path.join(data_dir, split, "metadata.jsonl")
    rows = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                r["fields"] = json.loads(r["ground_truth"])
                rows[r["id"]] = r
    return rows


def load_predictions(path):
    preds = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                preds[r["id"]] = r
    return preds


def match(truth, predicted):
    """(exact, soft) for one field."""
    kind = truth["kind"]
    got = normalize.value(kind, predicted)
    if got is None:
        return False, False
    wanted = [normalize.value(kind, x) for x in truth.get("accept", [truth["value"]])]
    if got in wanted:
        return True, True
    if kind in SOFT_KINDS:
        return False, any(w and difflib.SequenceMatcher(None, got, w).ratio() >= 0.8 for w in wanted)
    return False, False


def bag_f1(want, got):
    if not want:
        return None
    w, g = collections.Counter(want), collections.Counter(got)
    hit = sum((w & g).values())
    if not hit:
        return 0.0
    p, r = hit / sum(g.values()), hit / sum(w.values())
    return 2 * p * r / (p + r)


class Tally(object):
    def __init__(self):
        self.tp = self.soft = self.fp = self.fn = self.docs = 0

    def add(self, exact, soft, present, expected):
        if expected and exact:
            self.tp += 1
        if expected and soft:
            self.soft += 1
        if expected and not present:
            self.fn += 1

    def result(self, n_expected, n_predicted):
        def f1(hit):
            p = hit / n_predicted if n_predicted else 0.0
            r = hit / n_expected if n_expected else 0.0
            return 2 * p * r / (p + r) if p + r else 0.0
        return {"fields": n_expected, "predicted": n_predicted,
                "precision": round(self.tp / n_predicted, 4) if n_predicted else 0.0,
                "recall": round(self.tp / n_expected, 4) if n_expected else 0.0,
                "f1": round(f1(self.tp), 4), "soft_f1": round(f1(self.soft), 4)}


def score(truth, preds):
    unknown = sorted(set(preds) - set(truth))
    if unknown:
        raise SystemExit("ids not in this split: %s" % ", ".join(unknown[:5]))
    groups = collections.defaultdict(lambda: [Tally(), 0, 0])
    latin, arabic = collections.defaultdict(list), collections.defaultdict(list)
    for doc_id, t in truth.items():
        p = preds.get(doc_id, {})
        fields = p.get("fields") or {}
        fields = {k: v for k, v in fields.items() if v not in (None, "")}
        keys = [("all", "all"), ("doc_type", t["doc_type"]), ("language", t["language"]),
                ("layout", t["layout"]), ("condition", t["condition"])]
        for key, tf in t["fields"].items():
            exact, soft = match(tf, fields.get(key))
            for g in keys + [("kind", tf["kind"]), ("field", key)]:
                groups[g][0].add(exact, soft, key in fields, True)
                groups[g][1] += 1
                groups[g][2] += key in fields
        extra = [k for k in fields if k not in t["fields"]]
        for g in keys:
            groups[g][2] += len(extra)
        if "text" in p:
            for name, store, split_words in (("latin", latin, normalize.words_latin), ("arabic", arabic, normalize.words_arabic)):
                f = bag_f1(split_words(t["text"]), split_words(p["text"]))
                if f is not None:
                    for g in keys:
                        store[g].append(f)
    out = {"documents": len(truth), "with_prediction": len(set(preds) & set(truth)), "by": {}}
    for (dim, name), (tally, n_expected, n_predicted) in sorted(groups.items()):
        r = tally.result(n_expected, n_predicted)
        for label, store in (("text_f1_latin", latin), ("text_f1_arabic", arabic)):
            if store.get((dim, name)):
                r[label] = round(sum(store[(dim, name)]) / len(store[(dim, name)]), 4)
        out["by"].setdefault(dim, {})[name] = r
    out["overall"] = out["by"].pop("all")["all"]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m docbench.score", description="Score a predictions file.")
    ap.add_argument("predictions")
    ap.add_argument("--split", default="test", choices=("train", "validation", "test"))
    ap.add_argument("--data", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"))
    ap.add_argument("--json", help="write the full result to this file")
    args = ap.parse_args(argv)
    result = score(load_truth(args.data, args.split), load_predictions(args.predictions))
    o = result["overall"]
    print("%d documents, %d fields: F1 %.3f  precision %.3f  recall %.3f  soft F1 %.3f" % (
        result["documents"], o["fields"], o["f1"], o["precision"], o["recall"], o["soft_f1"]))
    if "text_f1_latin" in o:
        print("reading: Latin words F1 %.3f   Arabic words F1 %.3f" % (o["text_f1_latin"], o.get("text_f1_arabic", 0)))
    for dim in ("doc_type", "language", "layout", "condition", "kind"):
        print("  " + dim + ": " + "  ".join("%s %.3f" % (k, v["f1"]) for k, v in result["by"][dim].items()))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
