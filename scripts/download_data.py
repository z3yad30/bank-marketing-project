"""Download the Bank Marketing dataset from Kaggle into data/raw/.

Run from the project root:
    python scripts/download_data.py            (skips if the file already exists)
    python scripts/download_data.py --force    (download again)

Credentials are read from the .env file in the project root
(copy .env.example to .env and fill it in).
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

from dotenv import load_dotenv

DATASET = "henriqueyamahata/bank-marketing"
TARGET_FILE = "bank-additional-full.csv"
EXPECTED_SHAPE = (41188, 21)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PLACEHOLDERS = {"your_kaggle_username", "your_kaggle_api_key", "your_kaggle_api_token"}


def check_credentials():
    """Stop early with a clear message if the .env file is missing or not filled in."""
    username = os.getenv("KAGGLE_USERNAME", "")
    key = os.getenv("KAGGLE_KEY", "")
    token = os.getenv("KAGGLE_API_TOKEN", "")
    has_legacy = username and key and username not in PLACEHOLDERS and key not in PLACEHOLDERS
    has_token = token and token not in PLACEHOLDERS
    if not (has_legacy or has_token):
        sys.exit(
            "Kaggle credentials not found.\n"
            "1) Copy .env.example to .env\n"
            "2) Fill in KAGGLE_USERNAME and KAGGLE_KEY\n"
            "3) Run this script again."
        )


def verify(path):
    """Read the CSV and compare its shape with the expected one."""
    import pandas as pd

    df = pd.read_csv(path, sep=";")
    print(f"Loaded {path.name}: {df.shape[0]} rows x {df.shape[1]} columns")
    if df.shape != EXPECTED_SHAPE:
        print(f"WARNING: expected {EXPECTED_SHAPE[0]} rows x {EXPECTED_SHAPE[1]} columns.")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--force", action="store_true", help="download even if the file exists")
    args = parser.parse_args()

    load_dotenv(PROJECT_ROOT / ".env")
    target = RAW_DIR / TARGET_FILE

    if target.exists() and not args.force:
        print(f"{target} already exists. Use --force to download again.")
        verify(target)
        return

    check_credentials()
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    # Imported here, after load_dotenv(), so the kaggle package can see the credentials.
    from kaggle.api.kaggle_api_extended import KaggleApi

    api = KaggleApi()
    api.authenticate()
    print(f"Downloading {DATASET} ...")
    api.dataset_download_files(DATASET, path=str(RAW_DIR), unzip=True, quiet=False)

    # If the CSV landed in a sub-folder, move it to data/raw/
    if not target.exists():
        matches = list(RAW_DIR.rglob(TARGET_FILE))
        if not matches:
            sys.exit(f"Download finished but {TARGET_FILE} was not found in {RAW_DIR}.")
        shutil.move(str(matches[0]), str(target))

    print(f"Saved to {target}")
    verify(target)


if __name__ == "__main__":
    main()
