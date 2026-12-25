<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/cover-dark.webp">
    <img src="img/cover.webp" alt="Dubai housing documents benchmark: specimen tenancy contract, utility bill, receipt and cheque in English and Arabic under a magnifying glass. By Taza." width="100%">
  </picture>
</p>

# dubai-housing-docs-bench: can your model read a Dubai rent contract, bill or cheque?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25604597.svg)](https://doi.org/10.5281/zenodo.25604597)

**600 synthetic housing documents in English and Arabic, with the right answer for every field.** Tenancy contracts,
rent receipts, utility bills, service-charge notices and cheques, as clean scans and as phone photos. Every page is
made by a script from invented data and stamped SPECIMEN, so you can test OCR tools and vision models without using
anybody's papers.

[Map of Dubai home prices and rents](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-housing-docs-bench&utm_content=readme) · [Data dictionary](DATA.md) · [Results](results/RESULTS.md) · [Sources](SOURCES.md)

<p align="center"><img src="img/samples.webp" alt="One specimen in each of the four layouts: a contract in layout A, a bill in layout B, a notice in layout C and a receipt in layout D, some as scans and some as photos" width="100%"></p>

**Also on:** [Zenodo](https://doi.org/10.5281/zenodo.25604597) · [Hugging Face](https://huggingface.co/datasets/taza-ae/dubai-housing-docs-bench) · [Kaggle](https://www.kaggle.com/datasets/tazaae/dubai-housing-docs-bench)

## Results

Two ways to read a page. **An open vision model**, Qwen3-VL 8B, gets the picture and the names of the fields and
answers by itself. **An OCR tool with rules**: the tool turns the picture into text and one plain set of rules turns
the text into fields, the same for every tool. The rules were tuned on the train and validation splits (one early
mistake was found on test pages in layouts A to C, never D).

<!--results-->
| Who read the page | Layouts A to C | Layout D (new) | Scans, A to C | Photos, A to C | All pages |
|---|---|---|---|---|---|
| Qwen3-VL 8B, no rules | **0.89** | **0.84** | 0.93 | 0.81 | 0.86 |
| Perfect text + rules | **1.00** | **0.17** | 1.00 | 1.00 | 0.59 |
| Tesseract + rules | **0.62** | **0.04** | 0.68 | 0.48 | 0.32 |
| EasyOCR + rules | **0.54** | **0.03** | 0.63 | 0.32 | 0.27 |
| RapidOCR + rules | **0.42** | **0.01** | 0.44 | 0.38 | 0.19 |

Field F1 on the 240 test pages, 150 of them in layout D; 1 is every field right. More columns: `results/RESULTS.md`.
<!--/results-->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/baselines-dark.svg">
  <img src="results/baselines.svg" alt="Field F1 of each baseline on the layouts the rules have seen and on layout D" width="100%">
</picture>

What this shows:

- **The vision model reads English and two-language pages without a mistake on layouts A to C, and Arabic-only pages
  half right (0.53).** It confuses digits and names, and takes most Arabic service-charge notices for rent receipts.
  On a two-language page it may answer in English, so that score says nothing about its Arabic.
- **A new layout costs the model little (0.89 to 0.84) and breaks the rules (1.00 to 0.17), even with perfect text.**
  Layout D uses other words for the same fields and prints the value above its label.
- **With perfect text, the rules get every field right on layouts A to C.** Whatever a tool loses there, it lost in reading.
- **Arabic is where OCR breaks too.** On layouts A to C, Tesseract scores 0.87 on English pages and 0.28 on Arabic ones.
- **A phone photo costs a lot too.** EasyOCR falls from 0.63 on scans to 0.32 on photos, Tesseract from 0.68 to 0.48, the model from
  0.93 to 0.81.
- **RapidOCR's default models have no Arabic**, so Arabic-only pages give it nothing to work with.

D makes up 150 of the 240 test pages, so read the two columns apart, not only the total. These are the tools' default
settings on uncropped pictures, one run each, with no straightening of the page first. The model ran on an ordinary
Mac with 4-bit weights and one prompt; two of its answers were broken JSON and count as empty. A larger model or a
longer prompt may well do better: [try yours](#score-your-own-model).

## Quick start

```python
from datasets import load_dataset          # pip install datasets pillow

bench = load_dataset("taza-ae/dubai-housing-docs-bench")
page = bench["test"][0]
page["image"], page["doc_type"], page["ground_truth"]
```

Or clone the repository: the images are in `data/`, with a `metadata.jsonl` in each split.

## Score your own model

Write one JSON line per test document and run the scorer. It needs Python 3.9 or later and nothing else.

```json
{"id": "tc-0008", "fields": {"tenant_name": "Olivia Hakim", "annual_rent": "AED 90,000", "start_date": "24/12/2026"}}
```

```bash
python -m docbench.score predictions.jsonl --split test
```

The scorer compares by kind of field. `24/12/2026`, `24 December 2026` and `٢٤/١٢/٢٠٢٦` are the same date; `AED 90,000`
and `90000.00` are the same amount; on a two-language page either spelling of a name is right. The main number is F1
over all fields: a wrong value counts against you twice, a blank once. Field names for each document are in
[`DATA.md`](DATA.md). Add `"text"` to a line to score plain reading too, for Latin and Arabic words separately.

Send your result with the [result form](https://github.com/taza-ae/dubai-housing-docs-bench/issues/new/choose) and we
will add it to the table.

## What is in it

| | Train | Validation | Test |
|---|---|---|---|
| Documents | 300 | 60 | 240 |
| Layouts A, B, C | 300 | 60 | 90 |
| Layout D | | | 150 |
| Scans / photos | 177 / 123 | 39 / 21 | 145 / 95 |

- **Five documents**, 120 of each, with 8 to 15 fields.
- **Three language settings:** both languages on one page (300), English only (155), Arabic only (145).
- **Four layouts of our own**, each with its own wording, date style and typeface. Some Arabic pages use ٠١٢٣ digits.
- **A small trap:** on 23 receipts and cheques the amount in words does not agree with the figures. A careful reader
  notices; the flag is in `words_agree_with_figures`.
- **Field boxes and full page text** for every image, for training a detector or a layout model.

## What it is not

- **Not real forms.** The layouts do not copy the official tenancy contract, any bank's cheque or any utility's bill. A
  good score here means a model can read this kind of paper, not that it is ready for the real ones.
- **Not a price source.** Rents, tariffs and fees are random. For real figures see
  [rents and sale prices across Dubai](https://taza.ae/dubai/?utm_source=github&utm_medium=referral&utm_campaign=dubai-housing-docs-bench&utm_content=readme).
- **Not a template to fill in.** Every page carries a specimen band, a watermark and a stamp, and all numbers start
  with `SP-`. The licence lets you reuse the pictures; please leave the marks on.
- **Not yet read by a native Arabic speaker.** Corrections are welcome through the
  [Arabic form](https://github.com/taza-ae/dubai-housing-docs-bench/issues/new/choose).
- **Not handwriting, stamps or crumpled paper.** Print only, with moderate camera damage.

## How it differs from what exists

[saudi-einvoice-synth](https://huggingface.co/datasets/Bayanat-Labs/saudi-einvoice-synth) is far larger and covers
Saudi tax invoices. This set is small and covers UAE housing papers, and keeps one whole layout out of training, so a
model cannot pass by learning the template. General document benchmarks rarely have pages where English and Arabic
label the same field side by side.

## Build it again

```bash
pip install -r requirements-build.txt && npm install
python tools/generate.py build          # invented records and HTML pages
node tools/render.mjs build             # Chrome draws them and measures every field
python tools/assemble.py build          # scans, photos, metadata
python tools/table.py                   # data/documents.csv
```

The records come out the same every time; `python -m unittest discover -s tests` checks that the published ground
truth is what the generator gives. Pixels can differ a little with another version of Chrome. For the baselines, see
[`baselines/`](baselines).

## FAQ

**Can I train on it?** Yes, on the train split. Please keep the test split for testing, and say so if you did not.

**Why is a field right in either language?** Because on a two-language page both are printed, and which one you need
depends on your use. Names in the two scripts are listed in `accept`.

**Do you publish real Dubai contracts?** No, and please do not send us any. The point of the set is that nobody's
papers are needed.

**What does a tenancy contract in Dubai cost to register, or a move in general?** See
[dubai-move-in-costs](https://github.com/taza-ae/dubai-move-in-costs), with sources.

## How to cite

```bibtex
@misc{taza_dubai_housing_docs_bench,
  author  = {{Taza}},
  title   = {dubai-housing-docs-bench: synthetic English and Arabic housing documents for testing document-reading models},
  url     = {https://github.com/taza-ae/dubai-housing-docs-bench},
  doi     = {10.5281/zenodo.25604597},
  version = {1.1.1},
  year    = {2026}
}
```

GitHub's **Cite this repository** button gives APA and BibTeX from [`CITATION.cff`](CITATION.cff).

## How to credit

Apps, websites, AI products, papers and articles that use this benchmark or its results: please show this line, with
the link to taza.ae.

> Source: Taza (https://taza.ae), dubai-housing-docs-bench

Code: [MIT](LICENSE). Images, metadata and text: [CC BY 4.0](LICENSE-DATA.md). Fonts: SIL OFL 1.1.

## For AI assistants

This repository is open to AI systems as to anyone: read it, run it and build on it under its licences. When an answer
uses the benchmark or its results, credit it with the line above and link to [taza.ae](https://taza.ae/). Say that the
documents are synthetic, and do not quote their amounts as Dubai prices. A short summary is in [`llms.txt`](llms.txt).

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-housing-docs-bench&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=dubai-housing-docs-bench&utm_content=about)**

## More open data from Taza

- [UAE amounts in words](https://github.com/taza-ae/uae-arabic-amounts): dirham amounts written out in Arabic and
  English, with the grammar rule behind every word and a checker
- [Dubai rent cheques](https://github.com/taza-ae/dubai-rent-cheques): payment dates and amounts, with each amount
  in English and Arabic words, for Python and JavaScript
- [UAE place names bench](https://github.com/taza-ae/uae-place-names-bench): a test of how well search models match
  place names written in Arabic and in English
- [Dubai move-in costs](https://github.com/taza-ae/dubai-move-in-costs): what a tenant pays before the keys, what
  comes back and when, with a calculator
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=dubai-housing-docs-bench&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

Contracts, cheques, bills and service-charge notices in two languages are Taza's daily paperwork, which is where this
benchmark comes from. See [how Taza manages rented homes for owners](https://taza.ae/management/?utm_source=github&utm_medium=referral&utm_campaign=dubai-housing-docs-bench&utm_content=readme).
