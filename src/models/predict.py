"""Load the pretrained model once and turn a listing into a price and a typical range.

The model comes from fairnight (https://github.com/mpartovifar/fairnight, MIT); it was not
trained in this project. A pickle can run code when loaded, so the file is only opened after
its SHA-256 matches artifacts/SHA256SUMS. Use the package versions pinned in requirements.txt.
"""
import hashlib
import json
import os
from functools import lru_cache
from pathlib import Path

import joblib

from src.features.build_features import AMENITIES, build_features

ARTIFACTS_DIR = Path(os.environ.get("ARTIFACTS_DIR", Path(__file__).resolve().parents[2] / "artifacts"))
MODEL_FILE = "final-model.pkl"
MIN_PRICE_EUR, MAX_PRICE_EUR = 20, 300  # the model was trained on prices between 20 and 300 EUR


def _verified_model(artifacts_dir: Path):
    """Load the model only if it matches SHA256SUMS."""
    sums_file = artifacts_dir / "SHA256SUMS"
    if not sums_file.is_file():
        raise RuntimeError(f"{sums_file} is missing: the model cannot be verified.")
    sums = {}
    for line in sums_file.read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split("  ", 1)
            sums[name.strip().lstrip("*")] = digest
    actual = hashlib.sha256((artifacts_dir / MODEL_FILE).read_bytes()).hexdigest()
    if sums.get(MODEL_FILE) != actual:
        raise RuntimeError(f"{MODEL_FILE} does not match its checksum: it was not loaded.")
    return joblib.load(artifacts_dir / MODEL_FILE)


@lru_cache(maxsize=1)
def _load():
    """Read everything once: model, price range and metadata."""
    model = _verified_model(ARTIFACTS_DIR)
    price_range = json.loads((ARTIFACTS_DIR / "prediction-range.json").read_text(encoding="utf-8"))
    meta = json.loads((ARTIFACTS_DIR / "app-metadata.json").read_text(encoding="utf-8"))
    columns = list(getattr(model, "feature_names_in_", meta["feature_columns"]))
    if columns != meta["feature_columns"]:
        raise RuntimeError("The model and app-metadata.json disagree about the feature columns.")
    return model, price_range, meta


def get_options() -> dict:
    """Valid values for the inputs, taken from the model's metadata."""
    _, _, meta = _load()
    return {
        "neighbourhoods": meta["neighbourhoods"],  # name -> location score
        "property_types": meta["property_types"],
        "amenities": AMENITIES,
        "guests": [1, 2],
        "beds": [1, 2],
        "bathrooms": [1, 1.5, 2],
        "min_nights": [1, 30],
    }


def predict(listing: dict) -> dict:
    """Return {"price_eur": int, "range_eur": {"low": int, "high": int}} for a listing."""
    model, price_range, meta = _load()
    row = build_features(listing, meta)
    price = min(max(float(model.predict(row)[0]), MIN_PRICE_EUR), MAX_PRICE_EUR)
    low = min(price, max(MIN_PRICE_EUR, price + price_range["lower_residual"]))
    high = max(price, min(MAX_PRICE_EUR, price + price_range["upper_residual"]))
    return {"price_eur": round(price), "range_eur": {"low": round(low), "high": round(high)}}
