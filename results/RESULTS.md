# Baseline results

Test split, 240 documents. Written by `baselines/results.py` from the files in `baselines/predictions/`.

| System | Layouts A to C | Layout D (new) | Scans | Photos | English | Two languages | Arabic | All pages | Precision | Recall |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3-VL 8B, no rules | **0.889** | **0.840** | 0.928 | 0.812 | 1.000 | 1.000 | 0.525 | 0.859 | 0.868 | 0.849 |
| Perfect text + rules | **1.000** | **0.169** | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.589 | 0.905 | 0.436 |
| Tesseract + rules | **0.620** | **0.041** | 0.683 | 0.476 | 0.866 | 0.615 | 0.283 | 0.319 | 0.695 | 0.207 |
| EasyOCR + rules | **0.540** | **0.034** | 0.629 | 0.318 | 0.616 | 0.621 | 0.208 | 0.267 | 0.598 | 0.171 |
| RapidOCR + rules | **0.419** | **0.010** | 0.439 | 0.380 | 0.565 | 0.481 | 0.000 | 0.191 | 0.634 | 0.112 |

Field F1. Scans, photos and the three language columns are measured on layouts A to C; all pages, precision and recall on the 240 pages, of which 150 are layout D.

Reading alone, as an F1 over the words of the page:

| System | Latin words | Arabic words |
|---|---|---|
| Perfect text + rules | 1.000 | 1.000 |
| Tesseract + rules | 0.672 | 0.679 |
| EasyOCR + rules | 0.636 | 0.643 |
| RapidOCR + rules | 0.552 | 0.000 |

What was run:

- **Qwen3-VL 8B, no rules**: Qwen3-VL-8B-Instruct in 4 bits (mlx-community), mlx-vlm 0.8.6: an open vision model that is given the picture and the names of the fields, and nothing else; prompt in `baselines/vision_model.py`
- **Perfect text + rules**: the page's own text instead of OCR: what the rules could reach
- **Tesseract + rules**: tesseract.js 7.0.0, eng and ara models
- **EasyOCR + rules**: easyocr 1.7.2, ar and en
- **RapidOCR + rules**: rapidocr-onnxruntime 1.4.4, default models, no Arabic
