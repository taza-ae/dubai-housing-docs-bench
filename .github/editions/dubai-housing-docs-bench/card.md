<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-housing-docs-bench"><img src="img/cover.png" alt="Dubai housing documents benchmark: specimen contract, bill, receipt and cheque in English and Arabic. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai housing documents: can your model read them?

**600 synthetic housing documents in English and Arabic, with the right answer for every field.** Tenancy contracts,
rent receipts, utility bills, service-charge notices and cheques, as scans and as phone photos. People, companies,
buildings and amounts are invented, the four layouts are our own, and every page is stamped SPECIMEN.

**[Map of Dubai home prices and rents](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) (scorer, generator, baselines) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-housing-docs-bench)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-housing-docs-bench)<!--/kaggle-->

<!--hf-->
<p align="center"><img src="img/samples.webp" alt="One specimen in each of the four layouts" width="100%"></p>

```python
from datasets import load_dataset

bench = load_dataset("{{HF_ID}}/dubai-housing-docs-bench")
page = bench["test"][0]
page["image"], page["doc_type"], page["ground_truth"]
```
<!--/hf-->

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}).

## Split

Train 300, validation 60, test 240. Layouts A, B and C are in every split. **Layout D is only in the test** (150
pages): other words for the same fields, and the value printed above its label. A model that learned the template
fails there. Give the score for A to C and for D apart.

## Baselines

Qwen3-VL 8B, an open vision model, gets the picture and the names of the fields and answers by itself. In the other
rows an OCR tool reads the page and the same set of rules finds the fields. The model has no mistakes on English and
two-language pages of layouts A to C and is half right on Arabic-only ones (0.53).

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

## Fields

`ground_truth` is JSON: field → `kind`, `value` (dates `2026-03-05`, amounts `85000.00`) and `accept`, the spellings
that count. On a page in two languages both the English and the Arabic spelling are right. `boxes` gives the place
of every value, `text` the text of the page. `documents.csv` has the same values as a table. On 23 receipts and
cheques the amount in words does not agree with the figures, on purpose (`words_agree_with_figures`).

## Limits

- Not real forms: the layouts copy no official contract, bank cheque or utility bill. A good score does not prove a
  model ready for real papers.
- Amounts are random and say nothing about Dubai prices.
- Print only: no handwriting, ink stamps or crumpled paper.
- The Arabic has not yet been read by a native speaker.
- Please leave the specimen marks on the pictures.

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

## Credit

Images, metadata and text: CC BY 4.0. Code: MIT. Please show this line, with the link:

> Source: Taza (https://taza.ae), dubai-housing-docs-bench

Taza: the best [map of Dubai property](https://taza.ae/), open and free, with AI chat. Open data and tools from the
people who know Dubai homes best. Related: [uae-arabic-amounts](https://github.com/taza-ae/uae-arabic-amounts), dirham amounts in Arabic
and English words with the grammar rule behind every word.

To cite: Taza, "dubai-housing-docs-bench: synthetic English and Arabic housing documents for testing document-reading models",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_dubai_housing_docs_bench,
  author       = {{Taza}},
  title        = {dubai-housing-docs-bench: synthetic English and Arabic housing documents for testing document-reading models},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-housing-docs-bench}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), dubai-housing-docs-bench}
}
```
