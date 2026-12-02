import pytest

from src.models import predict as predict_module
from src.models.predict import get_options, predict


def test_predict_returns_price_and_range():
    result = predict({"neighbourhood": "Sol"})
    assert set(result) == {"price_eur", "range_eur"}
    assert set(result["range_eur"]) == {"low", "high"}
    assert 20 <= result["price_eur"] <= 300
    assert result["range_eur"]["low"] <= result["price_eur"] <= result["range_eur"]["high"]


def test_predict_is_deterministic():
    assert predict({"neighbourhood": "Sol"}) == predict({"neighbourhood": "Sol"})


def test_predict_rejects_unknown_neighbourhood():
    with pytest.raises(ValueError):
        predict({"neighbourhood": "Atlantis"})


def test_options_list_the_valid_values():
    options = get_options()
    assert "Sol" in options["neighbourhoods"]
    assert options["guests"] == [1, 2]
    assert "has_wifi" in options["amenities"]


def test_a_tampered_model_is_not_loaded(tmp_path):
    for name in ("final-model.pkl", "SHA256SUMS", "prediction-range.json", "app-metadata.json"):
        (tmp_path / name).write_bytes((predict_module.ARTIFACTS_DIR / name).read_bytes())
    (tmp_path / "final-model.pkl").write_bytes(b"not the real model")
    with pytest.raises(RuntimeError, match="checksum"):
        predict_module._verified_model(tmp_path)
