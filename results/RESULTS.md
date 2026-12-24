# Baseline results

Test split, 240 documents. Written by `baselines/results.py` from the files in `baselines/predictions/`.

| System | Field F1 | Precision | Recall | Layouts A to C | Layout D (new) | Scans | Photos | English | Two languages | Arabic |
|---|---|---|---|---|---|---|---|---|---|---|
| Perfect text + rules | **0.593** | 0.924 | 0.436 | 1.000 | 0.171 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Tesseract + rules | **0.319** | 0.701 | 0.206 | 0.619 | 0.040 | 0.683 | 0.472 | 0.866 | 0.615 | 0.278 |
| EasyOCR + rules | **0.267** | 0.609 | 0.171 | 0.540 | 0.034 | 0.629 | 0.318 | 0.616 | 0.621 | 0.208 |
| RapidOCR + rules | **0.192** | 0.661 | 0.112 | 0.419 | 0.010 | 0.439 | 0.380 | 0.565 | 0.481 | 0.000 |

Scans, photos and the three language columns are measured on layouts A to C.

Reading alone, as an F1 over the words of the page:

| System | Latin words | Arabic words |
|---|---|---|
| Perfect text + rules | 1.000 | 1.000 |
| Tesseract + rules | 0.672 | 0.677 |
| EasyOCR + rules | 0.634 | 0.642 |
| RapidOCR + rules | 0.550 | 0.000 |

What was run:

- **Perfect text + rules**: the page's own text instead of OCR: what the rules could reach
- **Tesseract + rules**: tesseract.js 7.0.0, eng and ara models
- **EasyOCR + rules**: easyocr 1.7.2, ar and en
- **RapidOCR + rules**: rapidocr-onnxruntime 1.4.4, default models, no Arabic
