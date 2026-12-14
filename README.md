# Bank Marketing: Term Deposit Subscription Analysis

A data analytics project on 41,176 telemarketing calls made by a Portuguese retail bank between
May 2008 and November 2010. The bank sells term deposits over the phone. 4,639 of those calls ended
in a subscription and 36,537 did not, so the question for the campaign is not whether a call can
work, it is which calls to make first. The project answers that with a segmentation, a ranking
model and a set of campaign recommendations, and it ships the analysis, the dashboard, a small
scoring app and the final report.

Everything here reproduces from the raw Kaggle file: four notebooks in order, a Power BI dashboard,
a Streamlit app that scores one client, and the written report.

Headline results on the held-out test set (8,236 calls, 928 subscribers):

- Logistic Regression on 19 features known before the call: ROC-AUC 0.8001, recall 0.6455 at the
  default 0.50 cut-off.
- The top 20% of the scored list captures 64.44% of the subscribers, a lift of 3.22; the top 10%
  captures 44.72%.
- Reaching 598 subscribers takes 1,648 calls with the ranking against about 5,307 without it.
- Trained on 2008-2009 and tested on 2010, the same model scores 0.5988, so the numbers above are a
  within-period result, not a forecast of a future campaign.

## What is in the repository

```
bank-marketing-project/
|-- README.md
|-- CHANGELOG.md                  every task, dated, newest first
|-- requirements.txt              packages for the notebooks and the dashboard data
|-- .env.example                  template for the Kaggle credentials
|-- .streamlit/config.toml        theme for the model UI
|-- data/
|   |-- raw/                      the Kaggle CSV, downloaded by the script, not committed
|   `-- processed/                bank_clean.csv, bank_model.csv, model_comparison.csv, model_predictions.csv
|-- notebooks/
|   |-- 01_data_understanding.ipynb
|   |-- 02_data_preparation.ipynb
|   |-- 03_eda.ipynb
|   `-- 04_modeling.ipynb
|-- figures/                      the 12 charts exported by notebook 03
|-- dashboard/                    bank_marketing.pbix, dax_measures.md, README.md, screenshots/
|-- model_ui/                     Streamlit scoring app, its artifacts and its own README
|-- docs/
|   |-- 00_problem_definition.md
|   |-- 01_quality_issues.md
|   |-- 02_prep_log.md
|   |-- eda_insights.md
|   |-- model_comparison.md
|   `-- 05_results_and_recommendations.md
|-- report/
|   |-- final_report.pdf          the final report, 17 pages
|   `-- presentation.pptx         the 12-slide deck
`-- scripts/
    |-- download_data.py          fetches the raw file from Kaggle
    `-- time_split_check.py       the period-split check behind the 0.5988 figure
```

Where to read what:

| File | What it holds |
|---|---|
| `report/final_report.pdf` | the whole project as one document, from problem to limitations |
| `docs/00_problem_definition.md` | scope, stakeholder, questions, KPIs, assumptions |
| `docs/01_quality_issues.md` | the ten data quality issues and the decision taken on each |
| `docs/02_prep_log.md` | the eight preparation steps and the row count after each |
| `docs/eda_insights.md` | eight findings with computed numbers, and the figures that show them |
| `docs/model_comparison.md` | models, feature sets, metrics, lift, importance, segmentation |
| `docs/05_results_and_recommendations.md` | findings with sources, seven recommendations, expected value, limitations |
| `dashboard/README.md` | the five dashboard pages, the CSV it reads, and how to refresh it |
| `model_ui/README.md` | the scoring app, its inputs, and what the model is and is not |

## The data

- Dataset: Bank Marketing, the telemarketing campaign file `bank-additional-full.csv`
  (41,188 rows, 21 columns).
- Published on Kaggle as [henriqueyamahata/bank-marketing](https://www.kaggle.com/datasets/henriqueyamahata/bank-marketing)
  and held in its original form at the UCI Machine Learning Repository.
- Source paper: Moro, S., Cortez, P. and Rita, P. (2014), "A data-driven approach to predict the
  success of bank telemarketing", *Decision Support Systems*, 62, 22-31,
  doi:10.1016/j.dss.2014.03.001.
- Target column: `y`, whether the client subscribed to a term deposit. 11.27% did.
- The raw file is not committed. `scripts/download_data.py` downloads it into `data/raw/` and
  refuses to run twice unless you pass `--force`.

## Requirements

| Tool | Version used |
|---|---|
| Python | 3.13 (notebook 03 was last run on 3.10.12; anything 3.10 or newer runs the notebooks) |
| scikit-learn | 1.7.2, recorded in `model_ui/model_metadata.json` |
| Streamlit | 1.30 or newer, for the model UI |
| joblib | 1.3 or newer, for the model UI |
| Power BI Desktop | a current version, to open the dashboard (Windows only) |
| Git | any recent version |

`requirements.txt` lists pandas, numpy, matplotlib, seaborn, scikit-learn, jupyter, openpyxl,
kaggle and python-dotenv without version pins, so a fresh install picks up the current releases.
`model_ui/requirements.txt` adds only Streamlit and joblib on top of it.

## Install

Run every command from the project root.

```
git clone https://github.com/z3yad30/bank-marketing-project.git
cd bank-marketing-project
python -m venv .venv
```

Activate the environment, on Windows:

```
.venv\Scripts\activate
```

or on macOS and Linux:

```
source .venv/bin/activate
```

Install the packages, then create the credentials file (`copy` on Windows, `cp` on macOS and
Linux):

```
pip install -r requirements.txt
copy .env.example .env
```

Fill in `KAGGLE_USERNAME` and `KAGGLE_KEY` in `.env` (kaggle.com > Settings > API > Create New
Token). The real `.env` is git-ignored and must never be committed. Then download the data:

```
python scripts/download_data.py
```

The file lands in `data/raw/bank-additional-full.csv`. The processed CSVs are already committed, so
notebooks 03 and 04, the dashboard and the model UI run without it; only notebooks 01 and 02 need
`data/raw/`.

## Run the notebooks in order

Each notebook reads the output of the one before it. Run them top to bottom, from the project root,
with the virtual environment active.

| Order | Notebook | Reads | Writes |
|---|---|---|---|
| 1 | `notebooks/01_data_understanding.ipynb` | `data/raw/bank-additional-full.csv` | nothing, it inspects and records the quality issues |
| 2 | `notebooks/02_data_preparation.ipynb` | the raw file | `data/processed/bank_clean.csv`, `data/processed/bank_model.csv` |
| 3 | `notebooks/03_eda.ipynb` | `bank_clean.csv` | the 12 charts in `figures/` |
| 4 | `notebooks/04_modeling.ipynb` | `bank_model.csv` | `model_comparison.csv`, `model_predictions.csv`, and the two model artifacts in `model_ui/` |

`bank_clean.csv` keeps all 41,176 rows and 30 columns (the 21 raw columns plus 9 derived ones),
including `duration`, and is the file the dashboard and the EDA use. `bank_model.csv` has the same
rows and 28 columns: it drops `duration` and the text target `y`, and keeps `y_binary` as the target
the model is trained on. The period-split check is a standalone script:

```
python scripts/time_split_check.py
```

## Refresh the dashboard

`dashboard/bank_marketing.pbix` is a Power BI Desktop report over `data/processed/bank_clean.csv`.
The path stored inside the file is an absolute path on the machine it was built on, so the first
time you open it you have to repoint the source:

1. Open `dashboard/bank_marketing.pbix` in Power BI Desktop.
2. **Home > Transform data > Data source settings**, select the CSV source, then **Change Source**.
3. Point it at your own copy of `data/processed/bank_clean.csv` and confirm.
4. **Home > Refresh**. The cards and charts update from the file.
5. Save the file locally. Do not commit a `.pbix` that points at a personal folder.

There is no server and no scheduled refresh: the report is a desktop file over a local CSV, and it
only needs refreshing when `bank_clean.csv` changes. `dashboard/README.md` has the five page
descriptions and the measures, `dashboard/dax_measures.md` the DAX behind them.

## Run the model UI

A Streamlit app that scores one client at a time with the same pipeline notebook 04 trains. The two
artifacts it needs, `model_ui/model.joblib` and `model_ui/model_metadata.json`, are committed, so
the app runs straight after a clone.

```
pip install -r model_ui/requirements.txt
streamlit run model_ui/app.py
```

Open <http://localhost:8501>. Fill in the client, or press **Load sample client** in the sidebar,
and the app shows the probability of subscribing, the verdict at the 0.50 cut-off, and how the
score compares with the 11.27% base rate. To rebuild the artifacts after changing the notebook:

```
python model_ui/train_model.py
```

`model_ui/README.md` covers the 19 inputs, the preprocessing and the limits of the model.

## The report and the presentation

- `report/final_report.pdf`: the final report, 17 pages, covering the problem and stakeholder, the
  data and its quality issues, the preparation steps, the methodology and the model choice, the key
  findings with numbers, the seven prioritized recommendations, and the limitations and risks. Every
  table names the project file its numbers come from.
- `report/presentation.pptx`: the 12-slide deck for the project discussion.

## Data source and assumptions

- **One row is one call, not one client.** The file has no client identifier, so repeat contacts
  cannot be linked and the same person may appear several times. Every rate in this project is a
  rate per call.
- **`unknown` is kept as a category.** 10,700 rows (25.98%) carry at least one `unknown` value, and
  those groups convert at rates of their own (5.15% for unknown `default` against 12.88% for a
  recorded no), so they are not filled with the mode. The two exceptions are `job` and `marital`,
  where the unknown group sits within 0.1 points of the recorded ones and the rows are a rounding
  error of the file.
- **`duration` is excluded from every model.** It correlates 0.4053 with the target, the highest of
  the numeric fields, but it is only known after the call. Kept in, it lifts the test score above
  0.9 and produces a model that cannot be used before dialling.
- **The economic indicators are period values, not client values.** `emp.var.rate`, `cons.price.idx`,
  `cons.conf.idx` and `nr.employed` are constant inside each of the 26 monthly blocks, and the file
  has no year column, so the year is inferred from the block order before the join. `euribor3m`
  varies inside a block and stays at call level.
- **Outliers are kept.** The 2,406 rows flagged by the interquartile rule in `campaign`, the 469 in
  `age` and the 2,963 in `duration` are valid records; they are grouped in the derived columns where
  a grouped view is needed.
- **Duplicates are dropped.** 12 exact duplicate rows are removed, which is why every count in the
  project is on 41,176 calls rather than 41,188.
- **The findings are associations, not causes.** Nothing here is an experiment. The channel, the
  month, the campaign count and the economic indicators are all chosen by the bank or by the
  calendar, and the groups differ in ways the file does not record.
- **The data is old.** May 2008 to November 2010, through the financial crisis, with Euribor moving
  from about 5.0% to about 1.3%. Rates, channel preferences and product design have changed since.
- **The model is a ranking signal, not a calibrated probability.** It is trained with balanced class
  weights, so the scores are inflated relative to the 11.27% base rate.
- **There is no cost or revenue column.** The value of the ranking is therefore stated in calls and
  subscribers, with money left as a formula in the report.

## Project history

The work was split into eight tasks, each on its own branch (`task-NN-short-name`) and merged
through a pull request; `CHANGELOG.md` records what each one changed.

| # | Task | Owner |
|---|---|---|
| 1 | Repo setup and problem definition | Project Lead |
| 2 | Data understanding and quality | Basel |
| 3 | Data preparation | Hesham Wael |
| 4 | EDA and visualization | Bassant Elkady |
| 5 | Analytical methodology (segmentation and model) | M. Mostafa |
| 6 | Interactive dashboard | Fatma |
| 7 | Results and interpretation | Basel |
| 8 | Storytelling, final report, documentation | Project Lead |
