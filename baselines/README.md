# Baselines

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

The runners add to a file that exists and skip the pages already in it: delete the file to start again. The saved
predictions are in [`predictions/`](predictions), so the scores can be checked without running any OCR.
