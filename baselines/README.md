# Baselines

## OCR and rules

Two steps: an OCR tool turns each image into text, then the same rules ([`extract.py`](extract.py)) turn the text into
fields. The rules were written against the train and validation splits and know the wordings of layouts A, B and C.

```bash
pip install -r requirements-baselines.txt && npm install
P=baselines/predictions

node baselines/ocr_tesseract.mjs data/test $P/tesseract.text.jsonl
python baselines/ocr_python.py easyocr data/test $P/easyocr.text.jsonl
python baselines/ocr_python.py rapidocr data/test $P/rapidocr.text.jsonl
python baselines/oracle_text.py data/test $P/oracle.text.jsonl      # the page's own text, no OCR

for t in tesseract easyocr rapidocr oracle; do python baselines/extract.py $P/$t.text.jsonl $P/$t.jsonl; done
python baselines/results.py
```

## A vision model, no rules

[`vision_model.py`](vision_model.py) gives an open vision model the picture and the names of the fields and takes its
JSON answer as it is: one prompt for all five documents, greedy decoding, nothing retried. It runs on a Mac with
Apple silicon and sends nothing anywhere.

```bash
pip install mlx-vlm==0.8.6
python baselines/vision_model.py mlx-community/Qwen3-VL-8B-Instruct-4bit data/test $P/qwen3-vl-8b.jsonl
python baselines/results.py
```

To add another model, run the same script with its name and add a line to `SYSTEMS` in [`results.py`](results.py).

## Notes

The runners add to a file that exists and skip the pages already in it: delete the file to start again. The saved
predictions are in [`predictions/`](predictions), so the scores can be checked without running any OCR.
