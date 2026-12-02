"""Turn a listing (a plain dict) into the one-row table the model expects.

The mapping follows fairnight's `build_row` (https://github.com/mpartovifar/fairnight,
examples/flask-api/app.py, MIT). The API validates the request first; this module only
fills defaults and maps API names to the model's columns, the same way for every request.
"""
import pandas as pd

AMENITIES = [
    "has_wifi", "has_kitchen", "has_air_conditioning", "has_heating", "has_washer",
    "has_elevator", "has_tv", "has_workspace", "has_dishwasher", "has_self_check_in",
]
DEFAULT_AMENITIES = {"has_wifi", "has_kitchen"}  # on unless the listing says otherwise
DEFAULTS = {
    "studio": False,
    "guests": 2,
    "beds": 1,
    "bathrooms": 1,
    "min_nights": 2,
    "property_type": "Entire rental unit",
}


def build_features(listing: dict, meta: dict) -> pd.DataFrame:
    """Return a one-row DataFrame with the model's columns, in the order of `meta`.

    `meta` is the content of app-metadata.json. Raises ValueError for an unknown neighbourhood.
    """
    neighbourhood = listing.get("neighbourhood")
    if neighbourhood not in meta["neighbourhoods"]:
        raise ValueError(f"'neighbourhood' must be one of {list(meta['neighbourhoods'])}")

    values = {**DEFAULTS, **{k: v for k, v in listing.items() if v is not None}}
    studio = bool(values["studio"])
    given = values.get("amenities") or {}
    flags = {flag: int(given.get(flag, flag in DEFAULT_AMENITIES)) for flag in AMENITIES}

    row = {
        "neighbourhood": neighbourhood,
        "location_score": meta["neighbourhoods"][neighbourhood],
        "property_type": values["property_type"],
        "accommodates": values["guests"],
        "bedrooms": 0 if studio else 1,
        "is_studio": int(studio),
        "beds": values["beds"],
        "bathrooms": float(values["bathrooms"]),
        "minimum_nights": values["min_nights"],
        **flags,
    }
    return pd.DataFrame([row])[meta["feature_columns"]]
