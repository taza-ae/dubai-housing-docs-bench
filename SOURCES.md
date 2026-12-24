# Sources

## The documents

No outside data. Names, companies, buildings, areas, banks, numbers and amounts are invented in
[`docbench/invent.py`](docbench/invent.py). The four layouts are drawn for this set in
[`docbench/layouts.css`](docbench/layouts.css) and do not follow the form of any authority, bank, utility or
management company. The contract clauses are our own words and are not legal wording to copy.

The amounts in words come from the writer of
[uae-arabic-amounts](https://github.com/taza-ae/uae-arabic-amounts) (MIT, Taza), which lists the grammar source of
every rule. **The Arabic on these pages has not yet been read by a native speaker.**

## Fonts

All under the SIL Open Font License 1.1, from [google/fonts](https://github.com/google/fonts); the licence files are
in [`fonts/`](fonts).

| Font | Used in |
|---|---|
| [Amiri](https://github.com/google/fonts/tree/main/ofl/amiri) | layout A |
| [IBM Plex Sans Arabic](https://github.com/google/fonts/tree/main/ofl/ibmplexsansarabic) | layout B, labels |
| [Cairo](https://github.com/google/fonts/tree/main/ofl/cairo) | layout C |
| [Noto Naskh Arabic](https://github.com/google/fonts/tree/main/ofl/notonaskharabic) | layout D |

## Tools that built it

| Tool | Version | Licence |
|---|---|---|
| [Puppeteer](https://github.com/puppeteer/puppeteer) with Chrome | see `package.json` | Apache-2.0 |
| [Pillow](https://github.com/python-pillow/Pillow) | 13.0.0 | MIT-CMU |
| [NumPy](https://github.com/numpy/numpy) | 2.4.6 | BSD-3-Clause |

## Tools that were tested

| Tool | Version | Licence |
|---|---|---|
| [tesseract.js](https://github.com/naptha/tesseract.js), models `eng` and `ara` | 7.0.0 | Apache-2.0 |
| [EasyOCR](https://github.com/JaidedAI/EasyOCR), languages `ar` and `en` | 1.7.2 | Apache-2.0 |
| [RapidOCR](https://github.com/RapidAI/RapidOCR) (`rapidocr-onnxruntime`), default models | 1.4.4 | Apache-2.0 |
| [Qwen3-VL-8B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct), 4-bit weights from [mlx-community](https://huggingface.co/mlx-community/Qwen3-VL-8B-Instruct-4bit), run with [mlx-vlm](https://github.com/Blaizzy/mlx-vlm) 0.8.6 | 8B, 4-bit | Apache-2.0 |

Run on 24 December 2026 with default settings on the images as they are, with no cropping or straightening first.
The tools are the work of their authors; `baselines/predictions/` holds only what they read from our images.
