"""Period-split check for the Task 5 model (Appendix A of docs/05_results_and_recommendations.md).

The Task 5 metrics come from a random 80/20 split of one 2008-2010 file. This script asks a
different question: does the same pipeline still rank clients when it is trained on the early
years and scored on a later one?

It uses the lean feature set and the preprocessing from notebooks/04_modeling.ipynb, and keeps
everything else identical so the only change is the split. The random split is included as a
control: it must reproduce the published ROC-AUC 0.8001 and top-20% capture 64.44%.

Run from the project root:

    python scripts/time_split_check.py
"""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DATA = "data/processed/bank_model.csv"
TARGET = "y_binary"
EXCLUDED = [
    "campaign_year",
    "age_group",
    "campaign_bucket",
    "quarter",
    "season",
    "euribor_level",
    "has_any_loan",
    "previously_contacted",
]
RANDOM_STATE = 42


def load():
    frame = pd.read_csv(DATA)
    return frame, frame[TARGET], frame.drop(columns=[TARGET])


def preprocessor(features, X):
    categorical = [c for c in features if not pd.api.types.is_numeric_dtype(X[c])]
    numerical = [c for c in features if c not in categorical]
    return ColumnTransformer(
        transformers=[
            (
                "num",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                numerical,
            ),
            (
                "cat",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("encoder", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                categorical,
            ),
        ]
    )


def evaluate(X, y, train_index, test_index, features, label):
    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor(features, X)),
            (
                "classifier",
                LogisticRegression(
                    max_iter=2000, class_weight="balanced", random_state=RANDOM_STATE
                ),
            ),
        ]
    )
    model.fit(X.loc[train_index, features], y.loc[train_index])
    probabilities = model.predict_proba(X.loc[test_index, features])[:, 1]

    actual = y.loc[test_index].to_numpy()
    scored = pd.DataFrame({"actual": actual, "probability": probabilities})
    scored = scored.sort_values("probability", ascending=False)
    top_20 = scored.head(int(np.ceil(0.2 * len(scored))))

    return {
        "split": label,
        "train_rows": len(train_index),
        "test_rows": len(test_index),
        "test_subscribers": int(actual.sum()),
        "test_rate_pct": round(actual.mean() * 100, 2),
        "roc_auc": round(roc_auc_score(actual, probabilities), 4),
        "top20_capture_pct": round(
            top_20["actual"].sum() / actual.sum() * 100, 2
        ),
        "top20_lift": round(
            top_20["actual"].mean() / actual.mean(), 2
        ),
    }


def main():
    frame, y, X = load()
    features = [c for c in X.columns if c not in EXCLUDED]

    X_train, X_test, _, _ = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    rows = [
        evaluate(
            X, y, X_train.index, X_test.index, features,
            "random 80/20 stratified (control)",
        )
    ]

    for label, train_years, test_years in [
        ("train 2008-2009, test 2010", [2008, 2009], [2010]),
        ("train 2008, test 2009-2010", [2008], [2009, 2010]),
    ]:
        train_index = frame.index[frame["campaign_year"].isin(train_years)]
        test_index = frame.index[frame["campaign_year"].isin(test_years)]
        rows.append(
            evaluate(X, y, train_index, test_index, features, label)
        )

    results = pd.DataFrame(rows)
    print(results.to_string(index=False))
    return results


if __name__ == "__main__":
    main()
