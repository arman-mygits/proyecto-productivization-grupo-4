import json
from pathlib import Path

import pytest

from src.features.build_features import AMENITIES, build_features

META = json.loads((Path(__file__).resolve().parents[1] / "artifacts" / "app-metadata.json").read_text())


def test_columns_and_order_match_the_model():
    row = build_features({"neighbourhood": "Sol"}, META)
    assert list(row.columns) == META["feature_columns"]
    assert len(row) == 1


def test_defaults_are_applied():
    row = build_features({"neighbourhood": "Sol"}, META).iloc[0]
    assert row["accommodates"] == 2 and row["beds"] == 1 and row["minimum_nights"] == 2
    assert row["bedrooms"] == 1 and row["is_studio"] == 0
    assert row["has_wifi"] == 1 and row["has_kitchen"] == 1 and row["has_tv"] == 0


def test_location_score_comes_from_the_neighbourhood():
    row = build_features({"neighbourhood": "Embajadores"}, META).iloc[0]
    assert row["location_score"] == META["neighbourhoods"]["Embajadores"]


def test_studio_has_no_bedroom():
    row = build_features({"neighbourhood": "Sol", "studio": True}, META).iloc[0]
    assert row["bedrooms"] == 0 and row["is_studio"] == 1


def test_amenities_override_defaults():
    row = build_features({"neighbourhood": "Sol", "amenities": {"has_wifi": False, "has_tv": True}}, META).iloc[0]
    assert row["has_wifi"] == 0 and row["has_tv"] == 1 and row["has_kitchen"] == 1
    assert all(flag in row.index for flag in AMENITIES)


def test_unknown_neighbourhood_is_rejected():
    with pytest.raises(ValueError):
        build_features({"neighbourhood": "Atlantis"}, META)
