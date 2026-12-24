# Changelog

## 1.0.1

- The upload check reads the whole Kaggle file list, not the first 200 names.
- DATA.md: `words_agree_with_figures` is `yes` or `no` in `documents.csv`.
- The documents, the answers and the scores are the same as in 1.0.0.

## 1.0.0

- 600 synthetic documents: five types, four layouts, English, Arabic and both together.
- Fixed split: 300 train, 60 validation, 240 test; layout D only in the test.
- Ground-truth fields, page text and field boxes for every image.
- Scorer with rules by kind of field; three OCR baselines and a perfect-text reference.
