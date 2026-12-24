"""Tests that need nothing beyond the standard library."""
import collections
import datetime
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "baselines")]

import extract  # noqa: E402
from docbench import html, invent, normalize, schema, score  # noqa: E402
from docbench.amounts import arabic, english  # noqa: E402

DATA = os.path.join(ROOT, "data")
PLAN = invent.plan()
RECORDS = [invent.record(d) for d in PLAN]


class Plan(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(len(PLAN), 600)
        self.assertEqual(len({d["id"] for d in PLAN}), 600)
        by_type = collections.Counter(d["doc_type"] for d in PLAN)
        self.assertEqual(set(by_type.values()), {120})
        self.assertEqual(collections.Counter(d["split"] for d in PLAN), {"train": 300, "validation": 60, "test": 240})

    def test_held_out_layout_only_in_test(self):
        for d in PLAN:
            if d["layout"] == schema.HELD_OUT_LAYOUT:
                self.assertEqual(d["split"], "test")
        seen = {d["layout"] for d in PLAN if d["split"] != "test"}
        self.assertEqual(seen, {"A", "B", "C"})

    def test_every_split_has_every_type_and_language(self):
        for split in ("train", "validation", "test"):
            docs = [d for d in PLAN if d["split"] == split]
            self.assertEqual({d["doc_type"] for d in docs}, set(schema.DOC_TYPES))
            self.assertEqual({d["language"] for d in docs}, set(schema.LANGUAGES))

    def test_same_plan_every_time(self):
        self.assertEqual(PLAN, invent.plan())
        self.assertEqual(invent.record(PLAN[17]), invent.record(PLAN[17]))


class Invented(unittest.TestCase):
    def test_identifiers_are_marked(self):
        for r in RECORDS:
            for key, v in r["values"].items():
                if schema.kind(key) == "id" and key != "unit_number":
                    self.assertTrue(v.startswith("SP-"), (r["id"], key, v))

    def test_organisations_say_specimen(self):
        pools = list(invent.BANK) + [invent.UTILITY_ISSUER, invent.OA_ISSUER]
        for en, ar in pools:
            self.assertIn("Specimen", en)
            self.assertTrue("نموذج" in ar or "النموذج" in ar, ar)
        import random
        c = invent.company(random.Random(1))
        self.assertIn("(Specimen)", c["en"])
        self.assertIn("(نموذج)", c["ar"])

    def test_sums(self):
        for r in RECORDS:
            v = r["values"]
            if r["doc_type"] == "utility_bill":
                self.assertEqual(v["total_due"], v["electricity_amount"] + v["water_amount"] + v["sewerage_amount"]
                                 + v["housing_fee"] + v["vat_amount"])
            if r["doc_type"] == "service_charge_notice":
                self.assertEqual(v["total_due"], v["service_charge_amount"] + v["previous_balance"])
                self.assertEqual(v["service_charge_amount"], round(v["unit_area_sqft"] * v["rate_per_sqft"] / 4))
            if r["doc_type"] == "tenancy_contract":
                self.assertEqual((v["end_date"] + datetime.timedelta(days=1)).day, v["start_date"].day)

    def test_words_agree_unless_planted(self):
        planted = 0
        for r in RECORDS:
            v = r["values"]
            if "amount_in_words" not in v:
                continue
            fils = v.get("amount", v.get("annual_rent"))
            same = v["amount_in_words"] == {"en": english.words(fils, only=True), "ar": arabic.words(fils, frame=True)}
            self.assertEqual(same, r["checks"].get("words_agree_with_figures", True), r["id"])
            planted += not same
        self.assertGreater(planted, 5)

    def test_truth_shapes(self):
        for r in RECORDS:
            for key, f in invent.truth(r).items():
                self.assertEqual(f["kind"], schema.kind(key))
                self.assertIsNotNone(normalize.value(f["kind"], f["value"]), (r["id"], key, f))


class Pages(unittest.TestCase):
    def test_every_page_is_marked_and_tagged(self):
        for r in RECORDS[::7]:
            page = html.page(r, "fonts")
            self.assertIn('class="band"', page)
            self.assertIn('class="wm"', page)
            self.assertIn('class="stamp"', page)
            for key in r["values"]:
                self.assertIn('data-f="%s"' % key, page, (r["id"], key))

    def test_languages(self):
        for r in RECORDS[::5]:
            page = html.page(r, "fonts")
            body = page.split("</style>")[1]
            has_ar_label = 'class="lab ar"' in body
            has_en_label = 'class="lab en"' in body
            self.assertEqual(has_ar_label, r["language"] in ("bi", "ar"))
            self.assertEqual(has_en_label, r["language"] in ("bi", "en"))


class Labels(unittest.TestCase):
    """Slips a reader of the pages found: a word from another paper, and an Arabic chart drawn from left to right."""

    def test_a_cheque_has_no_service_account(self):
        for r in RECORDS:
            if r["doc_type"] == "cheque":
                body = html.page(r, "fonts").split("</style>")[1]
                self.assertNotIn("Service Account", body, r["id"])
                self.assertNotIn("حساب الخدمة", body, r["id"])

    def test_the_utility_bill_keeps_its_own_word(self):
        self.assertEqual(schema.label("account_number", "D", "en", "utility_bill"), "Service Account")
        self.assertEqual(schema.label("account_number", "D", "en", "cheque"), "Drawer's Account")

    def test_months_run_right_to_left_on_arabic_pages(self):
        with open(os.path.join(ROOT, "docbench", "layouts.css"), encoding="utf-8") as f:
            css = f.read()
        self.assertIn(".lang-ar .bars{direction:rtl}", css)
        page = next(html.page(r, "fonts") for r in RECORDS if r["doc_type"] == "utility_bill" and r["language"] == "ar")
        self.assertIn("lang-ar", page.split("</style>")[1])


class Normalise(unittest.TestCase):
    def test_dates(self):
        for s in ("2026-03-05", "05/03/2026", "5 March 2026", "05-Mar-2026", "5 مارس 2026", "٠٥/٠٣/٢٠٢٦", "٥ مارس ٢٠٢٦"):
            self.assertEqual(normalize.date(s), "2026-03-05", s)
        self.assertIsNone(normalize.date("no date here"))

    def test_amounts(self):
        for s in ("AED 85,000.00", "85,000.00 AED", "85000", "85,000.00 Dirhams", "٨٥٬٠٠٠٫٠٠ درهم", "Dhs 85,000/-"):
            self.assertEqual(normalize.amount(s), "85000.00", s)
        self.assertEqual(normalize.amount("1,216.84"), "1216.84")

    def test_ids_and_text(self):
        self.assertEqual(normalize.ident("sp-tc 524292"), "SPTC524292")
        self.assertEqual(normalize.text("  Hassan   SMITH. "), "hassan smith")
        self.assertEqual(normalize.text("أحمدُ الإيجار"), normalize.text("احمد الايجار"))


class Scorer(unittest.TestCase):
    def setUp(self):
        self.truth = {}
        for r in RECORDS:
            if r["split"] == "validation":
                self.truth[r["id"]] = dict(r, fields=invent.truth(r), text="Total Due المبلغ 12")

    def test_perfect(self):
        preds = {i: {"id": i, "fields": {k: f["value"] for k, f in t["fields"].items()}, "text": t["text"]}
                 for i, t in self.truth.items()}
        out = score.score(self.truth, preds)
        self.assertEqual(out["overall"]["f1"], 1.0)
        self.assertEqual(out["overall"]["text_f1_latin"], 1.0)
        self.assertEqual(out["overall"]["text_f1_arabic"], 1.0)

    def test_empty_and_wrong(self):
        self.assertEqual(score.score(self.truth, {})["overall"]["f1"], 0.0)
        preds = {i: {"id": i, "fields": {k: "x" for k in t["fields"]}} for i, t in self.truth.items()}
        out = score.score(self.truth, preds)
        self.assertEqual(out["overall"]["f1"], 0.0)
        self.assertEqual(out["overall"]["predicted"], out["overall"]["fields"])

    def test_either_language_counts(self):
        doc_id, t = next((i, t) for i, t in self.truth.items() if t["language"] == "bi" and "tenant_name" in t["fields"])
        en, ar = t["fields"]["tenant_name"]["accept"]
        for spelling in (en, ar, en.upper()):
            exact, _ = score.match(t["fields"]["tenant_name"], spelling)
            self.assertTrue(exact)

    def test_soft_match(self):
        f = {"kind": "name", "value": "Hassan Smith", "accept": ["Hassan Smith"]}
        self.assertEqual(score.match(f, "Hasan Smith"), (False, True))
        self.assertEqual(score.match(f, "Omar Rahman"), (False, False))

    def test_unknown_id(self):
        with self.assertRaises(SystemExit):
            score.score(self.truth, {"zz-0001": {"id": "zz-0001", "fields": {}}})


@unittest.skipUnless(os.path.exists(os.path.join(DATA, "test", "metadata.jsonl")), "dataset not built")
class Dataset(unittest.TestCase):
    def test_files_match_the_plan(self):
        by_id = {r["id"]: r for r in RECORDS}
        seen = 0
        for split in ("train", "validation", "test"):
            with open(os.path.join(DATA, split, "metadata.jsonl"), encoding="utf-8") as f:
                rows = [json.loads(line) for line in f]
            for row in rows:
                rec = by_id[row["id"]]
                self.assertEqual(rec["split"], split)
                self.assertEqual(json.loads(row["ground_truth"]), invent.truth(rec), row["id"])
                self.assertTrue(os.path.exists(os.path.join(DATA, split, row["file_name"])))
                self.assertTrue(row["text"].strip())
                seen += 1
        self.assertEqual(seen, 600)

    def test_perfect_predictions_score_one(self):
        truth = score.load_truth(DATA, "test")
        preds = {i: {"id": i, "fields": {k: f["value"] for k, f in t["fields"].items()}, "text": t["text"]}
                 for i, t in truth.items()}
        self.assertEqual(score.score(truth, preds)["overall"]["f1"], 1.0)

    def test_rules_read_seen_layouts_from_perfect_text(self):
        """The reference line of the results table: with the page's own text, nothing is lost on layouts A to C."""
        for doc_id, t in score.load_truth(DATA, "validation").items():
            doc_type, fields = extract.extract(t["text"])
            self.assertEqual(doc_type, t["doc_type"])
            for key, f in t["fields"].items():
                self.assertTrue(key in fields and score.match(f, fields[key])[0], (doc_id, key, fields.get(key)))

    def test_boxes_lie_on_the_image(self):
        for split in ("train", "validation", "test"):
            with open(os.path.join(DATA, split, "metadata.jsonl"), encoding="utf-8") as f:
                for row in map(json.loads, f):
                    boxes = json.loads(row["boxes"])
                    self.assertEqual({b["field"] for b in boxes}, set(json.loads(row["ground_truth"])), row["id"])
                    for b in boxes:
                        x0, y0, x1, y1 = b["box"]
                        self.assertTrue(-4 <= x0 < x1 <= row["width"] + 4 and -4 <= y0 < y1 <= row["height"] + 4, (row["id"], b))


class Release(unittest.TestCase):
    def test_one_version_everywhere(self):
        """The starter notebook once read the files of an older release."""
        def read(*path):
            with open(os.path.join(ROOT, *path), encoding="utf-8") as f:
                return f.read()
        version = re.search(r'^version: "(.+)"', read("CITATION.cff"), re.M).group(1)
        self.assertIn("version = {%s}" % version, read("README.md"))
        self.assertIn("/v%s/" % version, read(".github", "editions", "dubai-housing-docs-bench", "notebook.py"))
        self.assertEqual(re.search(r"^## (\S+)", read("CHANGELOG.md"), re.M).group(1), version)


class Results(unittest.TestCase):
    def test_no_page_text_of_an_old_drawing(self):
        """The words in metadata.jsonl are what is printed: no cheque page may still carry the old label."""
        with open(os.path.join(DATA, "test", "metadata.jsonl"), encoding="utf-8") as f:
            for row in map(json.loads, f):
                if row["doc_type"] == "cheque":
                    self.assertNotIn("Service Account", row["text"], row["id"])
                    self.assertNotIn("حساب الخدمة", row["text"], row["id"])

    def test_every_system_read_every_page(self):
        import results
        ids = set(score.load_truth(DATA, "test"))
        for name, label, _ in results.SYSTEMS:
            preds = score.load_predictions(os.path.join(ROOT, "baselines", "predictions", name + ".jsonl"))
            self.assertEqual(set(preds), ids, label)

    def test_a_vision_model_is_in_the_table(self):
        import results
        self.assertTrue(any("vision model" in note for _, _, note in results.SYSTEMS))

    def test_the_two_layout_scores_come_first(self):
        """150 of the 240 pages are layout D, so the total alone misleads: it stands last."""
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            head = next(l for l in f if l.startswith("| Who read the page"))
        cols = [c.strip() for c in head.strip().strip("|").split("|")]
        self.assertEqual(cols[1:3], ["Layouts A to C", "Layout D (new)"])
        self.assertEqual(cols[-1], "All pages")


if __name__ == "__main__":
    unittest.main()
