#!/usr/bin/env python3
"""A plain rule-based extractor: from the text an OCR tool read to the fields of the benchmark.

    python baselines/extract.py TEXT.jsonl OUT.jsonl

TEXT.jsonl has {"id", "text"} per line. The extractor guesses the document type from the labels it finds. For
each field it looks for one of its labels, then reads the value on the same line, or on the line below, where a
row of labels is matched with a row of values from left to right.

It knows the label wordings of layouts A, B and C only, as a system built from the train split would. Layout D,
which appears only in the test split, has other wordings and puts the value above its label. The rules were
tuned on the train and validation splits. An early version was also looked at on test pages in layouts A to C, with
perfect text, which showed a mistake with labels in two languages; layout D was never used to tune them.

It is a baseline: no model and no training.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from docbench import normalize  # noqa: E402
from docbench.schema import DOC_TYPES, F, TYPE_FIELDS  # noqa: E402

SEEN = (0, 1, 2)   # layouts A, B, C
PATTERNS = {
    "date": re.compile(r"\d{4}-\d{1,2}-\d{1,2}|\d{1,2} ?[/.] ?\d{1,2} ?[/.] ?\d{4}|\d{1,2}[ \-]+[^\W\d_]+[ \-,]+\d{4}", re.I),
    "amount": re.compile(r"\d[\d,]*\.\d{2}(?!\d)", re.I),
    "id": re.compile(r"\bsp ?- ?[a-z]{2} ?- ?\d{4,}|\b[a-z]-\d{3,4}\b|\b\d{3,4}\b", re.I),
    "number": re.compile(r"\d[\d,]*(?:\.\d+)?", re.I),
    "int": re.compile(r"\b\d{1,2}\b", re.I),
}
ORDER = ("date", "amount", "id", "number", "int")
SAME = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "٫": ".", "٬": ",", "،": ","})
MARKS = re.compile("[\u064b-\u0652\u0670\u0640\u200e\u200f\u202a-\u202e\u2066-\u2069]")
ARABIC_RUN = re.compile(r"[\u0600-\u06ff][\u0600-\u06ff\s().,]*")


def clean(s):
    """Western digits, no vowel marks, single spaces. The value is read from this string."""
    return re.sub(r"\s+", " ", normalize.digits(MARKS.sub("", s)).translate({0x66B: ".", 0x66C: ","})).strip()


def light(s):
    """The same string, character for character, in lower case and with one spelling per Arabic letter."""
    return clean(s).translate(SAME).lower()


def labels_of(doc_type):
    out = {(light(F[key][lang][i]).strip(" .:"), key) for key in TYPE_FIELDS[doc_type] for lang in (1, 2) for i in SEEN}
    return sorted(out, key=lambda p: (-len(p[0]), p))


LABELS = {t: labels_of(t) for t in DOC_TYPES}
TITLES = {t: [light(DOC_TYPES[t]["title"][lang][i]) for lang in (0, 1) for i in SEEN] for t in DOC_TYPES}


def find_labels(line, labels):
    """Label matches in a line that do not overlap, longest labels first: [(start, end, field)]."""
    taken, hits = set(), []
    for lab, key in labels:
        for m in re.finditer(r"(?<!\w)%s(?!\w)" % re.escape(lab), line):
            span = range(m.start(), m.end())
            if taken.isdisjoint(span):
                taken.update(span)
                hits.append((m.start(), m.end(), key))
    return sorted(hits)


def guess_type(lines):
    joined = "\n".join(lines)

    def points(t):
        found = {k for line in lines for _, _, k in find_labels(line, LABELS[t])}
        return len(found) / float(len(TYPE_FIELDS[t])) + any(x in joined for x in TITLES[t])
    return max(DOC_TYPES, key=points)


def runs(s):
    """Split a mixed line into its Latin and Arabic runs, in order."""
    out, pos = [], 0
    for m in ARABIC_RUN.finditer(s):
        out += [("en", s[pos:m.start()]), ("ar", m.group(0))]
        pos = m.end()
    out.append(("en", s[pos:]))
    out = [(lang, x.strip(" :|_-.,[]")) for lang, x in out]
    return [(lang, x) for lang, x in out if sum(c.isalpha() for c in x) >= 2]


def values_in(kinds, s):
    """Give each kind in turn its value from the string s."""
    rest, slots, got = s, [], [None] * len(kinds)
    for kind in ORDER:                              # the strictest patterns take their text first
        for n, k in enumerate(kinds):
            if k == kind:
                m = PATTERNS[k].search(rest)
                if m:
                    got[n] = m.group(0)
                    rest = rest[:m.start()] + " " * (m.end() - m.start()) + rest[m.end():]
    slots = [n for n, k in enumerate(kinds) if k not in PATTERNS]
    if slots:
        r = runs(rest)
        script = "en" if any(lang == "en" for lang, _ in r) else "ar"
        words = [x for lang, x in r if lang == script]
        for n, x in zip(slots, words):
            got[n] = x
    return got


def extract(text):
    raw = [l for l in (clean(l) for l in text.splitlines()) if l]
    lines = [light(l) for l in raw]
    doc_type = guess_type(lines)
    hits = [find_labels(l, LABELS[doc_type]) for l in lines]
    fields = {}

    def keep(key, value):
        if value and key not in fields:
            fields[key] = value

    for i, line_hits in enumerate(hits):
        if not line_hits:
            continue
        missing = []
        for j, (start, end, key) in enumerate(line_hits):       # value on the same line, after the label
            stop = line_hits[j + 1][0] if j + 1 < len(line_hits) else len(lines[i])
            keep(key, values_in([F[key][0]], raw[i][end:stop])[0])
        first = line_hits[0]
        if first[2] not in fields and first[0] > 2:             # right-to-left row read from the left
            keep(first[2], values_in([F[first[2]][0]], raw[i][:first[0]])[0])
        for _, _, key in line_hits:
            if key not in fields and key not in missing:
                missing.append(key)
        below = i + 1                                           # skip lines that only repeat these labels
        while below < len(lines) and below <= i + 2 and hits[below] and {h[2] for h in hits[below]} <= set(missing):
            below += 1
        if missing and below < len(lines) and not hits[below]:
            for key, value in zip(missing, values_in([F[k][0] for k in missing], raw[below])):
                keep(key, value)
    if doc_type == "cheque":                                    # the bank's name stands alone, with no label
        fields.pop("bank_name", None)
        for line in raw:
            for lang, x in runs(line):
                if re.search(r"\bbank$|^بنك", x, re.I) and "bank_name" not in fields:
                    fields["bank_name"] = x
    return doc_type, fields


def main(argv):
    with open(argv[1], encoding="utf-8") as f, open(argv[2], "w", encoding="utf-8") as out:
        for line in f:
            if line.strip():
                r = json.loads(line)
                doc_type, fields = extract(r.get("text", ""))
                out.write(json.dumps({"id": r["id"], "doc_type": doc_type, "fields": fields, "text": r.get("text", "")},
                                     ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main(sys.argv)
