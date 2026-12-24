# Changelog

## 1.1.1

No change to the data, the tables or the code: the release that is archived on Zenodo, so that this work can be cited
by DOI.

## 1.1.0

- The table has a model that sees the page: Qwen3-VL 8B, run locally, with its script and its answers. 0.89 on layouts
  A to C and 0.84 on layout D; without a mistake on English and two-language pages of A to C, about half right on Arabic ones.
- Cheques in layout D say "Drawer's Account" (حساب الساحب). They said "Service Account", a label of the utility bill.
- The chart on Arabic utility bills runs from right to left, like the page around it.
- For these two, 59 of the 600 pictures were drawn again (42 in the test split) and the three OCR tools read them again.
  Their field F1 moved by at most 0.005. The right answers, the split and the other 541 pictures are the same.
- Results show layouts A to C and layout D first and the total last.
- The starter notebook reads the files of its own release.

## 1.0.1

- The upload check reads the whole Kaggle file list, not the first 200 names.
- DATA.md: `words_agree_with_figures` is `yes` or `no` in `documents.csv`.
- The documents, the answers and the scores are the same as in 1.0.0.

## 1.0.0

- 600 synthetic documents: five types, four layouts, English, Arabic and both together.
- Fixed split: 300 train, 60 validation, 240 test; layout D only in the test.
- Ground-truth fields, page text and field boxes for every image.
- Scorer with rules by kind of field; three OCR baselines and a perfect-text reference.
