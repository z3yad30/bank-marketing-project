# Bank Marketing: Term Deposit Subscription Analysis

Data analytics project that analyzes ~41,000 telemarketing calls of a Portuguese bank (2008-2010)
to find which clients are most likely to subscribe to a term deposit, and how the bank can target
its campaigns better.

> Status: project skeleton (Task 1). This README is completed in the final task.

## Dataset

- Source: [Kaggle - Bank Marketing](https://www.kaggle.com/datasets/henriqueyamahata/bank-marketing) (file `bank-additional-full.csv`)
- Original source: UCI Machine Learning Repository (Moro, Cortez and Rita, 2014)
- Target column: `y` (did the client subscribe to a term deposit?)
- The raw file is NOT stored in the repo. It is downloaded by a script (see below).

## Setup (Windows)

Requirements: Python 3.10+ and Git.

Run all commands from the project root:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and fill in your Kaggle username and API key
(kaggle.com > Settings > API > Create New Token). Then download the data:

```
python scripts\download_data.py
```

The file will be saved to `data/raw/bank-additional-full.csv`.

## Project structure

```
bank-marketing-project/
|-- README.md
|-- CHANGELOG.md
|-- requirements.txt
|-- .env.example          (template for Kaggle credentials; the real .env is NOT committed)
|-- scripts/              (download_data.py)
|-- data/
|   |-- raw/              (downloaded by the script, ignored by git)
|   `-- processed/        (bank_clean.csv, bank_model.csv, model_predictions.csv)
|-- notebooks/            (01_data_understanding, 02_data_preparation, 03_eda, 04_modeling)
|-- figures/              (exported charts)
|-- dashboard/            (Power BI file, dax_measures.md, screenshots/)
|-- docs/                 (problem definition, quality issues, prep log, results)
`-- report/               (presentation and final report)
```

## Workflow

| # | Task | Owner |
|---|---|---|
| 1 | Repo setup + problem definition | Project Lead |
| 2 | Data understanding and quality | Basel |
| 3 | Data preparation | Hesham Wael |
| 4 | EDA and visualization | Bassant Elkady |
| 5 | Analytical methodology (segmentation + model) | M. Mostafa |
| 6 | Interactive dashboard | Fatma |
| 7 | Results and interpretation | Basel |
| 8 | Storytelling, final report, documentation | Project Lead |

Branch naming: `task-NN-short-name`. Never push directly to `main`; open a Pull Request.

## How to run the analysis

Run the notebooks in this order (each one reads the output of the previous one):

1. `notebooks/01_data_understanding.ipynb`
2. `notebooks/02_data_preparation.ipynb`
3. `notebooks/03_eda.ipynb`
4. `notebooks/04_modeling.ipynb`

TODO (final task): dashboard refresh instructions, tool versions, assumptions, limitations.
