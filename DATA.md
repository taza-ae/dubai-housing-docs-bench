# Data dictionary

600 images of synthetic housing documents, with their ground truth. Everything on them is invented by
`docbench/invent.py` from a fixed seed.

## Layout of the folder

```
data/
  train/        300 images + metadata.jsonl    layouts A, B, C
  validation/    60 images + metadata.jsonl    layouts A, B, C
  test/         240 images + metadata.jsonl    layouts A, B, C (90) and D (150)
  documents.csv  one row per document, one column per field
```

`metadata.jsonl` is the form the Hugging Face `datasets` library reads as an image folder.

## Columns of `metadata.jsonl`

| Column | What it holds |
|---|---|
| `file_name` | The image, next to the metadata file |
| `id` | Document id: `tc` tenancy contract, `rr` rent receipt, `ub` utility bill, `sc` service-charge notice, `ch` cheque |
| `doc_type` | `tenancy_contract`, `rent_receipt`, `utility_bill`, `service_charge_notice`, `cheque` (120 of each) |
| `language` | `bi` English and Arabic (300), `en` (155), `ar` (145) |
| `layout` | `A`, `B`, `C`, `D`. Four designs of our own; `D` is only in the test split |
| `condition` | `scan` (361): slight skew, noise. `photo` (239): on a desk, at an angle, uneven light, a little blur |
| `width`, `height` | Pixels |
| `ground_truth` | JSON: field → `{"kind", "value", "accept"}` |
| `words_agree_with_figures` | For receipts and cheques: `false` (`no` in `documents.csv`) where the amount in words was made to differ from the figures. Empty elsewhere |
| `text` | The text of the page in reading order, without the specimen marks |
| `boxes` | JSON list of `{"field", "lang", "text", "box"}`; `box` is `[x0, y0, x1, y1]` in pixels of the image |

## Ground truth

- `value` is the canonical form: dates as `2026-03-05`, amounts as `85000.00`, numbers without separators.
- `accept` lists the spellings that count as right. On a page in two languages both the English and the Arabic
  spelling are right.
- `kind` decides how the scorer compares: `id`, `date`, `amount`, `number`, `int`, `name`, `text`, `words`.

## Fields by document

| Document | Fields |
|---|---|
| Tenancy contract (14) | `contract_number`, `issue_date`, `landlord_name`, `tenant_name`, `building_name`, `unit_number`, `area_name`, `property_type`, `start_date`, `end_date`, `annual_rent`, `amount_in_words`, `security_deposit`, `number_of_cheques` |
| Rent receipt (11 or 12) | `receipt_number`, `issue_date`, `payer_name`, `payee_name`, `amount`, `amount_in_words`, `payment_method`, `cheque_number` (when paid by cheque), `period_start`, `period_end`, `unit_number`, `building_name` |
| Utility bill (15) | `account_number`, `bill_number`, `issue_date`, `due_date`, `customer_name`, `unit_number`, `building_name`, `electricity_kwh`, `water_gallons`, `electricity_amount`, `water_amount`, `sewerage_amount`, `housing_fee`, `vat_amount`, `total_due` |
| Service-charge notice (13) | `notice_number`, `issue_date`, `due_date`, `owner_name`, `unit_number`, `building_name`, `unit_area_sqft`, `rate_per_sqft`, `period_start`, `period_end`, `service_charge_amount`, `previous_balance`, `total_due` |
| Cheque (8) | `cheque_number`, `issue_date`, `pay_to`, `amount`, `amount_in_words`, `drawer_name`, `account_number`, `bank_name` |

7,359 field values in all, 2,946 of them in the test split.

## What is hard about it

- **Four wordings for one field.** "Annual Rent", "Yearly Rent" and so on, a different one in each layout, in both languages.
- **Layout D** has its own wordings and prints the value above its label. A system tuned on the train split meets it for the first time in the test.
- **Digits.** Arabic-only pages in layouts B and D use Arabic-Indic digits (٠ to ٩).
- **Four date styles**, with month names in two languages.
- **Look-alikes.** Utility bills carry a chart of earlier months; cheques carry a printed line of digits.
- **23 pages where words and figures disagree**, on purpose. The right answer is to read both as printed.

## Amounts and tariffs

Rents, tariffs, fees and rates are random numbers in a plausible shape. They are not Dubai prices and say nothing
about any area or building.
