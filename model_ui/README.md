# Model UI

A small Streamlit app that scores one client at a time with the final model from
`notebooks/04_modeling.ipynb`: Logistic Regression on the lean feature set, with
a held-out ROC-AUC of 0.800.

## Files

| File | What it does |
|---|---|
| `app.py` | the Streamlit app |
| `train_model.py` | retrains the notebook's model and writes the two artifacts |
| `artifacts.py` | feature list, preprocessing and artifact loading shared by the app and the training script |
| `model.joblib` | the saved scikit-learn pipeline (committed, ~8 KB) |
| `model_metadata.json` | feature list, input options and defaults, metrics (committed) |
| `requirements.txt` | the two packages the app needs on top of the project requirements |

The two artifacts are committed so the app runs straight after a clone. They are
tiny, and the repo already commits the processed CSVs. Regenerate them at any
time with `python model_ui/train_model.py`.

## Install and run

From the project root:

```
pip install -r requirements.txt
pip install -r model_ui/requirements.txt
streamlit run model_ui/app.py
```

Then open <http://localhost:8501>. The project's `requirements.txt` is untouched:
`model_ui/requirements.txt` only adds `streamlit` and `joblib`, because pandas,
numpy and scikit-learn are already listed there.

## What the app does

- It takes the 19 inputs of the notebook's lean feature set: the 27 predictor
  columns of `data/processed/bank_model.csv` minus the target and the eight
  derived columns the notebook drops (`campaign_year`, `age_group`,
  `campaign_bucket`, `quarter`, `season`, `euribor_level`, `has_any_loan`,
  `previously_contacted`).
- It applies the same preprocessing the notebook does, through the same
  scikit-learn pipeline: median imputation and standard scaling for numeric
  columns, most-frequent imputation and one-hot encoding for categorical
  columns, fitted on the training rows only.
- It shows the predicted probability of subscribing, the verdict at the model's
  0.50 cut-off, and how the probability compares with the 11.3% share of clients
  who subscribed in the data.
- The economic indicators (`emp.var.rate`, `cons.price.idx`, `cons.conf.idx`,
  `euribor3m`, `nr.employed`) describe market conditions at the time of the call,
  not the client. They sit in a collapsed section and are pre-filled with the
  typical values in the data; change them only when scoring a different period.
- **Load sample client** in the sidebar fills the form with one realistic client
  so the app can be tried in two clicks.

## What the model is, and what it is not

- **Is:** a logistic regression trained on 41,176 telemarketing calls from a
  Portuguese retail bank between 2008 and 2010 (UCI Bank Marketing dataset). It
  ranks clients by how often clients with that profile subscribed.
- **Is not causal.** The scores describe associations in that historical data.
  A high score does not mean calling the client causes a subscription, and a low
  score does not mean the client would not subscribe.
- **Has no `duration` feature.** Call duration is only known after the call, so
  including it would leak the outcome.
- **Is not calibrated.** The model is trained with balanced class weights, so
  probabilities are inflated relative to the 11.3% base rate and are best read as
  a ranking signal, not as an absolute conversion rate.
- **Is not a credit, pricing or compliance decision**, and it has not been
  validated on clients outside this dataset.

## Retraining

```
python model_ui/train_model.py
```

It uses the same 80/20 stratified split (`random_state=42`), the same
preprocessing, the same two candidate models with the same hyperparameters and
the same selection rule as the notebook (highest held-out ROC-AUC, which selects
Logistic Regression). The last section of `notebooks/04_modeling.ipynb` writes
the same two files, so the notebook and the app stay in step.
