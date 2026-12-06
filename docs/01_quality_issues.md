# Data Understanding & Quality Issues Report

- **Task:** Task 2 — Data Understanding & Quality (`task-02-data-understanding`)
- **Owner:** Basel
- **Source Dataset:** `data/raw/bank-additional-full.csv` (UCI Machine Learning Repository / Kaggle `henriqueyamahata/bank-marketing`, originally Moro, Cortez, and Rita, 2014)
- **Notebook:** [`notebooks/01_data_understanding.ipynb`](../notebooks/01_data_understanding.ipynb)
- **Next Step:** Hand off to Hesham Wael (Task 3: Data Preparation)

---

## 1. Dataset Summary & Unit of Analysis

- **Dimensions:** `41,188` rows × `21` columns (`20` input attributes + `1` binary target `y`).
- **Time Period:** May 2008 to November 2010, ordered chronologically across `26` sequential monthly blocks (`7` blocks in 2008, `10` in 2009, `9` in 2010).
- **Unit of Analysis:** **One row = one marketing call** in the current campaign. There is no `client_id`, so repeat contacts across campaigns cannot be joined at the individual client level.
- **File Delimiter:** Semicolon-separated (`sep=';'`), not comma-separated.
- **Baseline Target Distribution:** `36,548` `"no"` (`88.73%`) and `4,640` `"yes"` (`11.27%`) — an overall conversion rate of `11.27%` and an imbalance ratio of `7.88 : 1`.

---

## 2. Quality Issues Table (Handoff to Task 3)

| Issue | Column | Size | Recommended action |
|---|---|---|---|
| Data leakage (post-call attribute) | `duration` | `41,188` rows (`100%`; `r = +0.4053` with `y`) | Keep in `bank_clean.csv` for retrospective EDA/dashboarding only; **drop completely from `bank_model.csv`** and all predictive models. |
| Missing values coded as `'unknown'` (MNAR signal) | `default` | `8,597` rows (`20.87%`) | **Keep `'unknown'` as its own category** (do NOT drop or impute with mode; `default == 'unknown'` converts at `5.15%` vs `12.88%` for `'no'`). |
| Missing values coded as `'unknown'` | `education` | `1,731` rows (`4.20%`) | Keep `'unknown'` as its own category (or document clearly if imputed; converts at `14.50%` vs `11.12%` for known levels). |
| Missing values coded as `'unknown'` (co-occurring pair) | `housing`, `loan` | `990` rows (`2.40%`, identical rows in both) | Keep `'unknown'` as its own category (or impute consistently for both together) and ensure `has_any_loan` handles `'unknown'` explicitly. |
| Missing values coded as `'unknown'` | `job` | `330` rows (`0.80%`) | Impute with mode (`'admin.'`) or keep `'unknown'` as a small category; document choice in `02_prep_log.md`. |
| Missing values coded as `'unknown'` | `marital` | `80` rows (`0.19%`) | Impute with mode (`'married'`) or keep `'unknown'`; negligible impact (`0.19%`) — document choice in `02_prep_log.md`. |
| Exact duplicate rows | All 21 columns | `12` duplicate rows (`24` rows across 12 pairs; 11 `no`, 1 `yes`) | Drop the `12` exact duplicate rows (`keep='first'`) and assert `41,188 -> 41,176` rows. Do NOT drop the `2,021` near-duplicates differing by `duration`. |
| Sentinel value for "not contacted before" | `pdays` | `39,673` rows with `999` (`96.32%`) | Create `previously_contacted` (`0` if `pdays == 999`, else `1`; `1,515` rows = `1`). Do not average or scale raw `999` as continuous days; handle `999` (e.g., flag or exclude from numeric scaling). |
| Cross-column discrepancy (`pdays = 999` while `previous > 0`) | `pdays`, `previous`, `poutcome` | `4,110` rows (`9.98%`, all `poutcome = 'failure'`) | Do not overwrite `pdays` or `previous`; clearly document that `previously_contacted` (`pdays != 999`, `n=1,515`) reflects recent recorded contact while `previous > 0` (`n=5,625`) reflects any prior campaign contact. |
| Extreme right-skewed outliers (`> 6` calls, max `56`) | `campaign` | `2,406` rows (`5.84%` by IQR `> 6.0`) | **Do NOT remove rows** (call count is central to business questions); bin into `campaign_bucket` (`1`, `2 to 3`, `4+`). |
| Right-skewed outliers (`> 69.5` yrs, max `98`) & minors (`17` yrs) | `age` | `469` IQR outliers (`1.14%`); `5` rows aged `17` | **Do NOT remove rows** (valid elderly/student records); group via `age_group` and verify binning covers `17–98`. |
| Right-skewed outliers (`> 644.5s`, max `4,918s`) | `duration` | `2,963` rows (`7.19%` by IQR `> 644.5s`) | **Do NOT remove rows** (longer calls strongly associate with `'yes'`); retain raw values in `bank_clean.csv` and drop column in `bank_model.csv`. |
| Zero-second call records | `duration` | `4` rows (`0.01%`, all `y = 'no'`) | Keep in `bank_clean.csv` as valid zero-duration failed/unanswered call attempts (already excluded from `bank_model.csv`). |
| Near-constant / sparse category | `default` (`'yes'`), `education` (`'illiterate'`) | `3` rows (`0.01%`) for `default='yes'`; `18` rows (`0.04%`) for `'illiterate'` | Keep as-is or avoid overfitting on `default='yes'` (e.g., treat `default` carefully in modeling; `default` has virtually only `'no'` and `'unknown'`). |
| Severe class imbalance | `y` | `36,548` `'no'` (`88.73%`) vs `4,640` `'yes'` (`11.27%`) | Encode `y_binary` (`0`/`1`) in Task 3; use stratified splits, `class_weight='balanced'` or threshold tuning, and ROC-AUC / recall / precision / lift in Task 5. |
| Missing `year` column & missing calendar months | `month` (missing `year`, `jan`, `feb`) | `41,188` rows (`jan`, `feb` absent; `sep` 2008 absent) | If splitting/re-joining economic indicators in Task 3, infer `year` (2008 / 2009 / 2010) from the `26` sequential chronological row blocks before joining on `(month, year)` — joining on `month` alone causes many-to-many row duplication! |
| No unique client identifier | Dataset-wide (missing `client_id`) | `41,188` rows (`100%`) | Treat each row as a call (not a guaranteed unique customer) and note non-independence of repeat contacts across campaigns. |
| Punctuation & string formatting inconsistencies | `job`, `education`, `marital`, economic columns | `10,422` `'admin.'`; `6` dotted `education` values; `5` dotted econ column names | Keep agreed column names intact; optionally clean display labels (e.g., `'admin.'` -> `'admin'`) in `bank_clean.csv` ONLY if documented in `02_prep_log.md` and shared with Tasks 4–6. Note `'divorced'` includes widowed. |
| Temporal & channel sampling skew | `month`, `contact`, economic indicators | `67.23%` calls in 2008 (`3.09%–6.09%` yes except the tiny `oct` and `dec` blocks) vs `5.00%` in 2010 (`45.31%–57.55%` yes) | Do not treat `month` conversion differences as pure seasonality; report macro context (`euribor3m`, `nr.employed`) alongside `month` and use stratified/time-aware validation notes. |

---

## 3. Verification Details & Key Numbers (Observed in Raw Data)

### 3.1 Missing Values Summary (`NaN` = `0`, `'unknown'` = `10,700` rows / `25.98%`)
- `default`: `8,597` (`20.87%`) — conversion rate is `5.15%` when `'unknown'` vs `12.88%` when known.
- `education`: `1,731` (`4.20%`) — conversion rate is `14.50%` when `'unknown'` vs `11.12%` when known.
- `housing`: `990` (`2.40%`) — conversion rate is `10.81%` when `'unknown'` vs `11.28%` when known.
- `loan`: `990` (`2.40%`) — **exact same `990` rows** as `housing == 'unknown'`.
- `job`: `330` (`0.80%`) — conversion rate is `11.21%` when `'unknown'` vs `11.27%` when known.
- `marital`: `80` (`0.19%`) — conversion rate is `15.00%` when `'unknown'` vs `11.26%` when known.

### 3.2 Outlier Summary (IQR Rule, No Rows Removed)
| Column | Q1 | Median | Q3 | IQR | Lower Fence | Upper Fence | Outliers Count | Share of Dataset | Observed Range |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `age` | `32.0` | `38.0` | `47.0` | `15.0` | `9.5` | `69.5` | `469` (all above) | `1.14%` | `17` – `98` years |
| `duration` | `102.0` | `180.0` | `319.0` | `217.0` | `-223.5` | `644.5` | `2,963` (all above) | `7.19%` | `0` – `4,918` sec |
| `campaign` | `1.0` | `2.0` | `3.0` | `2.0` | `-2.0` | `6.0` | `2,406` (all above) | `5.84%` | `1` – `56` calls |

### 3.3 `duration` Data Leakage Evidence
- **`y = 'no'` (`n = 36,548`):** Mean = `220.84s`, Median = `163.5s`, Std = `207.10s`, Range = `0–4,918s`.
- **`y = 'yes'` (`n = 4,640`):** Mean = `553.19s`, Median = `449.0s`, Std = `401.17s`, Range = `37–4,199s`.
- **Linear association:** Pearson `r = +0.4053` with `y_binary` (highest of any feature). Excluding `duration` from `bank_model.csv` is mandatory for a realistic pre-call predictive model.

---

## 4. Privacy, Scope, and Reliability Assessment

1. **Privacy:** Direct personal identifiers (names, phone numbers, IDs, addresses, `client_id`) are absent. Quasi-identifiers (`age`, `job`, `marital`, `education`, `month`, `day_of_week`) remain, so all outputs and dashboards must stay aggregated and never spotlight individual rare records.
2. **Age of the Data:** Data spans **May 2008 to November 2010** (>15 years old) during the European financial crisis (`euribor3m` shifted from `~5.0%` down to `~0.63%–1.3%`). Interest-rate sensitivity and channel preferences (telemarketing vs. digital/mobile banking) have evolved significantly since 2010.
3. **Single-Bank Scope:** Drawn from **one Portuguese bank** only; findings cannot be assumed to generalize directly to other banks, countries, or products, and lack of call cost/deposit revenue figures prevents direct financial ROI calculation.
4. **Correlation vs. Causation:** Observational campaign records show associations under the bank's 2008–2010 targeting rules (for example, `2010` had `5.00%` of call volume but `45.31%–57.55%` conversion rates alongside low Euribor and smaller targeted campaigns). No column should be interpreted as directly causing subscription.

---

## 5. Conventions for Downstream Tasks (Tasks 3–6)

- **Expected Task 3 Derived Column Names:** `age_group`, `previously_contacted`, `campaign_bucket`, `y_binary`, `quarter` / `season`, `has_any_loan`, `euribor_level`.
- **Two Output Files for Task 3:**
  - `data/processed/bank_clean.csv` — includes `duration` and derived columns for EDA (Task 4) and Dashboard (Task 6).
  - `data/processed/bank_model.csv` — **excludes `duration`** (and raw string target if replaced by `y_binary`, documented clearly) for Modeling (Task 5).
- **Consistent Target Colors (Tasks 4 & 6):**
  - `yes` (Subscribed): `#2A9D8F` (teal)
  - `no` (Did not subscribe): `#E76F51` (coral)
