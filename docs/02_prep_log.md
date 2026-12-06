# Data Preparation Log

**Author:** Hesham Wael  
**Date:** 2026-12-05  
**Source file:** `data/raw/bank-additional-full.csv`  
**Notebook:** `notebooks/02_data_preparation.ipynb`  

---

## Output Files

- **`data/processed/bank_clean.csv`** (`41,176` rows, `30` columns) — full cleaned dataset with derived features and `duration` included (for EDA and the dashboard).
- **`data/processed/bank_model.csv`** (`41,176` rows, `28` columns) — same cleaned data without `duration` (to avoid data leakage) and without the text `y` column (uses `y_binary` instead) for modeling.

After cleaning, the overall subscription rate is **11.27%** (`4,639` subscribed out of `41,176` calls).

---

## Preparation Steps

| step | what changed | rows before | rows after |
| --- | --- | --- | --- |
| 0. Load raw data | Read `bank-additional-full.csv` with `sep=';'` (21 columns). | 41,188 | 41,188 |
| 1. Drop duplicates | Removed 12 exact duplicate rows (`keep='first'`). Kept rows that only differed in `duration`. | 41,188 | 41,176 |
| 2. Clean text values | Trimmed whitespace, changed `'admin.'` to `'admin'` in `job`, and replaced `.` with `_` in `education`. | 41,176 | 41,176 |
| 3. Handle `'unknown'` | Filled `'unknown'` with the mode in `job` (330 rows) and `marital` (80 rows). Kept `'unknown'` as a separate category in `default`, `education`, `housing`, and `loan`. | 41,176 | 41,176 |
| 4. Check types & ranges | Set explicit int, float, and string types and verified value ranges. Did not drop valid extreme values in `age`, `campaign`, or `duration`. | 41,176 | 41,176 |
| 5. Add derived columns | Added `y_binary`, `age_group`, `previously_contacted`, `campaign_bucket`, `quarter`, `season`, `has_any_loan`, and `euribor_level`. | 41,176 | 41,176 |
| 6. Economic table check | Inferred `campaign_year` (2008–2010) from the 26 monthly blocks; split and re-joined the four indicators constant within each block after asserting one unique value per group, while keeping call-level `euribor3m` (up to 22 distinct values per block). | 41,176 | 41,176 |
| 7. Export files | Saved `bank_clean.csv` and `bank_model.csv` into `data/processed/`. | 41,176 | 41,176 |

---

## How `'unknown'` Values Were Handled

- **`default` (8,596 rows / 20.88%):** Kept as `'unknown'`. The conversion rate for `'unknown'` is 5.15% compared to 12.88% for `'no'`, so replacing it with the mode would lose useful information.
- **`education` (1,730 rows / 4.20%):** Kept as `'unknown'` because its conversion rate (14.50%) is noticeably higher than the rest (11.12%).
- **`housing` & `loan` (990 rows / 2.40% each):** Both are `'unknown'` on the exact same 990 rows. Kept as `'unknown'` so `has_any_loan` can reflect that clearly.
- **`job` (330 rows / 0.80%):** Replaced with `'admin'` (mode). Very small share and almost the same conversion rate as known values.
- **`marital` (80 rows / 0.19%):** Replaced with `'married'` (mode) since it is less than 0.2% of the data.

---

## New Columns Added

| Column | Type | Description | Values / Breakdown |
| --- | --- | --- | --- |
| `campaign_year` | int64 | Year inferred from the 26 monthly blocks (May 2008 – Nov 2010) | 2008, 2009, 2010 |
| `y_binary` | int64 | Numeric target (`1` = yes, `0` = no) | 0: 36,537 (88.73%) / 1: 4,639 (11.27%) |
| `age_group` | string | Age brackets covering ages 17 to 98 | 26-35 (14,844), 36-45 (12,839), 46-55 (8,247), 56-65 (2,963), 17-25 (1,665), 66+ (618) |
| `previously_contacted` | int64 | From `pdays`: `0` if `pdays == 999`, otherwise `1` | 0: 39,661 / 1: 1,515 |
| `campaign_bucket` | string | Grouped number of contacts in the current campaign | 1 (17,634), 2 to 3 (15,908), 4+ (7,634) |
| `quarter` | string | Quarter derived from `month` | Q2 (21,716), Q3 (13,915), Q4 (4,999), Q1 (546) |
| `season` | string | Season derived from `month` | Summer (18,663), Spring (16,944), Autumn (5,387), Winter (182) |
| `has_any_loan` | string | Combined from `housing` and `loan` | yes (24,128), no (16,058), unknown (990) |
| `euribor_level` | string | Grouped `euribor3m` rate (`<2.0`, `2.0–4.5`, `>4.5`) | high (24,080), low (13,494), medium (3,602) |

The cutoffs follow the observed distribution: 13,494 calls fall below 2.0, 3,602 in 2.0–4.5, and 24,080 above 4.5, preserving low, middle, and high rate groups.

---

## Notes for EDA, Modeling & Dashboard

- Valid outliers in `age`, `campaign`, and `duration` were kept as-is; use `age_group` and `campaign_bucket` where grouped views make more sense.
- `duration` is only in `bank_clean.csv` — do not use it for prediction.
- Text labels were normalized: `job` value `'admin.'` became `'admin'`, and dots in `education` became underscores (e.g. `high_school`, `basic_4y`).
- Target colors agreed by the team: `yes = "#2A9D8F"`, `no = "#E76F51"`.