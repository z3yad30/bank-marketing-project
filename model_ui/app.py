"""Streamlit app for the term-deposit subscription model.

The app loads ``model_ui/model.joblib`` (saved by ``train_model.py`` or by the
last cell of ``notebooks/04_modeling.ipynb``), collects the same 19 inputs the
modeling notebook feeds the model, and shows the predicted probability of
subscription plus a plain-language verdict.

Run from the project root:

    streamlit run model_ui/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from model_ui.artifacts import MODEL_FILENAME, load_artifacts  # noqa: E402

# A realistic client used by the "Load sample client" button.
SAMPLE_CLIENT = {
    "age": 35,
    "job": "admin",
    "marital": "single",
    "education": "university_degree",
    "default": "no",
    "housing": "yes",
    "loan": "no",
    "contact": "cellular",
    "month": "mar",
    "day_of_week": "thu",
    "campaign": 1,
    "pdays": 999,
    "previous": 0,
    "poutcome": "nonexistent",
}

INTEGER_FIELDS = {"age", "campaign", "pdays", "previous"}

FIELD_LABELS = {
    "age": "Age (years)",
    "job": "Job",
    "marital": "Marital status",
    "education": "Education",
    "default": "Credit in default?",
    "housing": "Housing loan?",
    "loan": "Personal loan?",
    "contact": "Contact channel",
    "month": "Month of last contact",
    "day_of_week": "Day of last contact",
    "campaign": "Contacts in this campaign",
    "pdays": "Days since the previous campaign",
    "previous": "Contacts before this campaign",
    "poutcome": "Outcome of the previous campaign",
    "emp.var.rate": "Employment variation rate",
    "cons.price.idx": "Consumer price index",
    "cons.conf.idx": "Consumer confidence index",
    "euribor3m": "3-month Euribor",
    "nr.employed": "Number of employees (thousands)",
}

FIELD_HELP = {
    "campaign": "Number of contacts made during this campaign for this client, including the last one.",
    "pdays": "Days since the client was last contacted in a previous campaign. 999 means the client was never contacted before.",
    "previous": "Number of contacts made before this campaign for this client.",
    "contact": "How the client was reached for this campaign.",
    "emp.var.rate": "Quarterly employment variation rate published by the bank's statistics office.",
    "cons.price.idx": "Monthly consumer price index.",
    "cons.conf.idx": "Monthly consumer confidence index.",
    "euribor3m": "Daily 3-month Euribor rate.",
    "nr.employed": "Quarterly number of employees, in thousands.",
}

CARD_CSS = """
<style>
.block-container { padding-top: 2.4rem; max-width: 1080px; }
.app-subtitle { color: #5b6472; font-size: 1.02rem; margin-top: -0.4rem; }
.result-card {
    border: 1px solid rgba(49, 51, 63, 0.14);
    border-radius: 14px;
    padding: 1.35rem 1.5rem;
    background: linear-gradient(135deg, #f8fafc 0%, #eef3fa 100%);
    margin-top: 0.6rem;
}
.result-label {
    font-size: 0.74rem;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: #5b6472;
    font-weight: 600;
}
.result-prob { font-size: 2.9rem; font-weight: 700; line-height: 1.15; color: #1f2937; }
.result-verdict { font-size: 1.22rem; font-weight: 650; margin-top: 0.35rem; }
.verdict-high { color: #0b6b3f; }
.verdict-low { color: #9a3412; }
.result-note { color: #404a5a; font-size: 0.93rem; margin-top: 0.55rem; }
.result-foot { color: #6b7280; font-size: 0.82rem; margin-top: 0.85rem; }
</style>
"""


def pretty(value: str) -> str:
    """Turn a dataset code such as ``university_degree`` into a readable label."""
    text = str(value).replace("_", " ")
    return text[:1].upper() + text[1:]


@st.cache_resource(show_spinner=False)
def load_model():
    return load_artifacts(APP_DIR)


def init_state(metadata: dict) -> None:
    """Give every widget its starting value once, before the widgets exist."""
    defaults = dict(metadata["categorical_defaults"])
    defaults.update(metadata["numeric_defaults"])
    for key, value in defaults.items():
        if key in INTEGER_FIELDS:
            value = int(round(value))
        st.session_state.setdefault(key, value)


def load_sample_client() -> None:
    for key, value in SAMPLE_CLIENT.items():
        st.session_state[key] = value


def categorical_input(column: str, metadata: dict, container) -> str:
    options = metadata["categorical_options"][column]
    return container.selectbox(
        FIELD_LABELS.get(column, pretty(column)),
        options=options,
        format_func=pretty,
        key=column,
        help=FIELD_HELP.get(column),
    )


def numeric_input(column: str, metadata: dict, container, integer: bool):
    bounds = metadata["numeric_bounds"][column]
    return container.number_input(
        FIELD_LABELS.get(column, pretty(column)),
        min_value=int(bounds["min"]) if integer else float(bounds["min"]),
        max_value=int(bounds["max"]) if integer else float(bounds["max"]),
        step=1 if integer else 0.01,
        key=column,
        help=FIELD_HELP.get(column),
        format="%d" if integer else "%.3f",
    )


def render_result(probability: float, threshold: float, metadata: dict) -> None:
    percent = probability * 100
    positive = probability >= threshold
    verdict = "Likely to subscribe" if positive else "Unlikely to subscribe"
    verdict_class = "verdict-high" if positive else "verdict-low"
    note = (
        f"Above the model's {threshold:.0%} decision cut-off. Worth calling early in the campaign."
        if positive
        else f"Below the model's {threshold:.0%} decision cut-off. Lower priority than the clients ranked above it."
    )
    base_rate = metadata["positive_rate"]
    comparison = "higher" if probability > base_rate else "lower"

    st.markdown(
        f"""
        <div class="result-card">
            <div class="result-label">Predicted probability of subscription</div>
            <div class="result-prob">{percent:.1f}%</div>
            <div class="result-verdict {verdict_class}">{verdict}</div>
            <div class="result-note">{note}</div>
            <div class="result-note">That is {comparison} than the {base_rate:.1%} share of clients
            who subscribed in the historical data.</div>
            <div class="result-foot">Model: {metadata["model_name"]}, {len(metadata["feature_columns"])} features,
            held-out ROC-AUC {metadata["metrics"]["ROC-AUC"]:.3f}. Trained on 2008-2010 Portuguese
            bank data, so read it as a ranking signal, not a guarantee.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.progress(min(max(probability, 0.0), 1.0))


def main() -> None:
    st.set_page_config(
        page_title="Term Deposit Subscription Predictor",
        page_icon=":bar_chart:",
        layout="wide",
    )
    st.markdown(CARD_CSS, unsafe_allow_html=True)

    st.title("Term Deposit Subscription Predictor")
    st.markdown(
        '<p class="app-subtitle">Enter a client and the details of the campaign call. '
        "The model estimates how likely this client is to subscribe to a term deposit.</p>",
        unsafe_allow_html=True,
    )

    if not (APP_DIR / MODEL_FILENAME).exists():
        st.error(
            "No saved model found in model_ui/. Run `python model_ui/train_model.py` "
            "from the project root, then reload this page."
        )
        st.stop()

    model, metadata = load_model()
    init_state(metadata)

    with st.sidebar:
        st.header("How to use this")
        st.markdown(
            "Fill in the client's profile and the campaign details, then press "
            "**Predict subscription likelihood**.\n\n"
            "The economic indicators are market conditions at the time of the call. "
            "They are pre-filled with the typical values in the data; change them only "
            "if you are scoring a different period."
        )
        st.button(
            "Load sample client",
            on_click=load_sample_client,
            use_container_width=True,
            help="Fills the form with a typical client so you can try the app quickly.",
        )
        st.divider()
        st.caption(
            f"Model: {metadata['model_name']} · {metadata['training_rows']:,} rows · "
            f"base subscription rate {metadata['positive_rate']:.1%}"
        )

    with st.form("client_form"):
        st.markdown("#### Client profile")
        left, right = st.columns(2)
        numeric_input("age", metadata, left, integer=True)
        categorical_input("job", metadata, left)
        categorical_input("marital", metadata, right)
        categorical_input("education", metadata, right)

        st.markdown("#### Products held with the bank")
        first, second, third = st.columns(3)
        categorical_input("default", metadata, first)
        categorical_input("housing", metadata, second)
        categorical_input("loan", metadata, third)

        st.markdown("#### This campaign")
        left, right = st.columns(2)
        categorical_input("contact", metadata, left)
        categorical_input("month", metadata, left)
        categorical_input("day_of_week", metadata, right)
        numeric_input("campaign", metadata, right, integer=True)

        st.markdown("#### Previous campaign history")
        first, second, third = st.columns(3)
        numeric_input("pdays", metadata, first, integer=True)
        numeric_input("previous", metadata, second, integer=True)
        categorical_input("poutcome", metadata, third)

        with st.expander("Economic context at the time of the call"):
            left, right = st.columns(2)
            for index, column in enumerate(metadata["numerical_columns"]):
                if column in {"age", "campaign", "pdays", "previous"}:
                    continue
                numeric_input(column, metadata, left if index % 2 == 0 else right, integer=False)

        submitted = st.form_submit_button(
            "Predict subscription likelihood",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        client = pd.DataFrame(
            [{column: st.session_state[column] for column in metadata["feature_columns"]}]
        )
        probability = float(model.predict_proba(client)[0, 1])
        st.session_state["prediction"] = probability

    if "prediction" in st.session_state:
        render_result(
            probability=st.session_state["prediction"],
            threshold=metadata["decision_threshold"],
            metadata=metadata,
        )
    else:
        st.info("No prediction yet. Fill in the form and press the button to see a result.")


main()
