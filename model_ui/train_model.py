"""Train the term-deposit model and save it for the Streamlit app.

This repeats the final model of ``notebooks/04_modeling.ipynb``: the lean
feature set, the same preprocessing pipeline, the same 80/20 stratified split
(``random_state=42``) and the same two candidate models with the same
hyperparameters. The candidate with the higher held-out ROC-AUC is saved, which
is the notebook's own selection rule (Logistic Regression).

Usage (from the project root):

    python model_ui/train_model.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from model_ui.artifacts import (  # noqa: E402
    RANDOM_STATE,
    TARGET,
    create_preprocessor,
    lean_feature_columns,
    load_modeling_data,
    save_artifacts,
)


def evaluate(y_true, predictions, probabilities) -> dict[str, float]:
    return {
        "Accuracy": accuracy_score(y_true, predictions),
        "Precision": precision_score(y_true, predictions, zero_division=0),
        "Recall": recall_score(y_true, predictions, zero_division=0),
        "F1-Score": f1_score(y_true, predictions, zero_division=0),
        "ROC-AUC": roc_auc_score(y_true, probabilities),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-path",
        type=Path,
        default=PROJECT_ROOT / "data" / "processed" / "bank_model.csv",
        help="Modeling dataset (default: data/processed/bank_model.csv)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "model_ui",
        help="Where model.joblib and model_metadata.json are written",
    )
    args = parser.parse_args()

    df = load_modeling_data(args.data_path)
    feature_columns = lean_feature_columns(df)

    X = df[feature_columns]
    y = df[TARGET].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    candidates = {
        "Logistic Regression": LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            random_state=RANDOM_STATE,
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=300,
            class_weight="balanced",
            random_state=RANDOM_STATE,
            n_jobs=-1,
        ),
    }

    comparison = []
    fitted_models = {}
    for model_name, classifier in candidates.items():
        model = Pipeline(
            steps=[
                ("preprocessor", create_preprocessor(feature_columns, X)),
                ("classifier", classifier),
            ]
        )
        model.fit(X_train, y_train)
        probabilities = model.predict_proba(X_test)[:, 1]
        predictions = model.predict(X_test)
        metrics = evaluate(y_test, predictions, probabilities)
        comparison.append({"Model": model_name, **metrics})
        fitted_models[model_name] = model
        print(
            f"{model_name}: ROC-AUC {metrics['ROC-AUC']:.4f}, "
            f"F1 {metrics['F1-Score']:.4f}, accuracy {metrics['Accuracy']:.4f}"
        )

    best = max(comparison, key=lambda row: row["ROC-AUC"])
    best_name = best["Model"]
    best_metrics = {key: value for key, value in best.items() if key != "Model"}

    model_path, metadata_path = save_artifacts(
        model=fitted_models[best_name],
        df=df,
        model_name=best_name,
        feature_columns=feature_columns,
        metrics=best_metrics,
        output_dir=args.output_dir,
    )

    print(f"\nSelected model: {best_name} (highest held-out ROC-AUC)")
    print(f"Features: {len(feature_columns)}")
    print(f"Saved model to: {model_path}")
    print(f"Saved metadata to: {metadata_path}")


if __name__ == "__main__":
    main()
