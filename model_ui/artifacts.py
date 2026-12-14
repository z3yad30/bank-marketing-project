"""Shared model-artifact helpers for the model UI.

Everything here mirrors ``notebooks/04_modeling.ipynb``: the lean feature set
built in section 4, the preprocessing factory from section 5 (median imputation
+ standard scaling for numeric columns, most-frequent imputation + one-hot
encoding for categorical columns) and the 80/20 stratified split with
``random_state=42``.
"""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RANDOM_STATE = 42
TARGET = "y_binary"
DECISION_THRESHOLD = 0.5

# Derived helper columns dropped by the notebook's lean feature set.
FEATURES_TO_EXCLUDE = [
    "campaign_year",
    "age_group",
    "campaign_bucket",
    "quarter",
    "season",
    "euribor_level",
    "has_any_loan",
    "previously_contacted",
]

MODEL_FILENAME = "model.joblib"
METADATA_FILENAME = "model_metadata.json"


def load_modeling_data(data_path: Path) -> pd.DataFrame:
    """Read the modeling dataset produced by the data-preparation task."""
    if not Path(data_path).exists():
        raise FileNotFoundError(
            f"Dataset not found: {data_path}. Run the data-preparation step first."
        )
    df = pd.read_csv(data_path)
    if TARGET not in df.columns:
        raise ValueError(f"{TARGET} is missing from {data_path}")
    return df


def lean_feature_columns(df: pd.DataFrame) -> list[str]:
    """Feature columns the modeling notebook uses for the final models."""
    return [
        column
        for column in df.columns
        if column != TARGET and column not in FEATURES_TO_EXCLUDE
    ]


def split_columns(X: pd.DataFrame) -> tuple[list[str], list[str]]:
    """Split feature columns the same way the notebook does."""
    categorical = [
        column
        for column in X.columns
        if not pd.api.types.is_numeric_dtype(X[column])
        or pd.api.types.is_bool_dtype(X[column])
    ]
    numerical = [column for column in X.columns if column not in categorical]
    return categorical, numerical


def create_preprocessor(feature_columns: list[str], X: pd.DataFrame) -> ColumnTransformer:
    """Build the preprocessing pipeline from section 5 of the notebook."""
    categorical_columns, numerical_columns = split_columns(X[feature_columns])

    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numerical_columns),
            ("cat", categorical_transformer, categorical_columns),
        ]
    )


def build_metadata(
    df: pd.DataFrame,
    model_name: str,
    feature_columns: list[str],
    metrics: dict[str, float],
) -> dict:
    """Describe the artifact so the app can build its inputs without the CSV."""
    categorical_columns, numerical_columns = split_columns(df[feature_columns])

    categorical_options = {
        column: sorted(df[column].dropna().astype(str).unique().tolist())
        for column in categorical_columns
    }
    categorical_defaults = {
        column: str(df[column].mode().iloc[0]) for column in categorical_columns
    }
    numeric_defaults = {
        column: float(df[column].median()) for column in numerical_columns
    }
    numeric_bounds = {
        column: {
            "min": float(df[column].min()),
            "max": float(df[column].max()),
        }
        for column in numerical_columns
    }

    return {
        "model_name": model_name,
        "feature_columns": list(feature_columns),
        "categorical_columns": categorical_columns,
        "numerical_columns": numerical_columns,
        "categorical_options": categorical_options,
        "categorical_defaults": categorical_defaults,
        "numeric_defaults": numeric_defaults,
        "numeric_bounds": numeric_bounds,
        "decision_threshold": DECISION_THRESHOLD,
        "positive_rate": float(df[TARGET].mean()),
        "training_rows": int(len(df)),
        "random_state": RANDOM_STATE,
        "metrics": metrics,
        "training_data": "data/processed/bank_model.csv",
        "sklearn_version": sklearn.__version__,
    }


def save_artifacts(
    model,
    df: pd.DataFrame,
    model_name: str,
    feature_columns: list[str],
    metrics: dict[str, float],
    output_dir: Path,
) -> tuple[Path, Path]:
    """Write ``model.joblib`` and ``model_metadata.json`` into ``output_dir``."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    model_path = output_dir / MODEL_FILENAME
    metadata_path = output_dir / METADATA_FILENAME

    joblib.dump(model, model_path)
    metadata = build_metadata(
        df=df,
        model_name=model_name,
        feature_columns=feature_columns,
        metrics=metrics,
    )
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n")

    return model_path, metadata_path


def load_artifacts(model_dir: Path):
    """Load the saved pipeline and its metadata."""
    model_dir = Path(model_dir)
    model = joblib.load(model_dir / MODEL_FILENAME)
    metadata = json.loads((model_dir / METADATA_FILENAME).read_text())
    return model, metadata
