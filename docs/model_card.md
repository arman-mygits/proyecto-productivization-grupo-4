# Model card

## Origin and credit

The model was **not trained in this project**. It is the final LightGBM model from the open-source [fairnight](https://github.com/mpartovifar/fairnight) project by Michael Arman Partovifar (code MIT, documents CC BY 4.0). It is derived from [Inside Airbnb](https://insideairbnb.com/get-the-data/) data (CC BY 4.0). This project is independent and not affiliated with Airbnb or Inside Airbnb. Full details are in fairnight's [model card](https://github.com/mpartovifar/fairnight/blob/main/MODEL_CARD.md).

## What it does

It suggests a nightly price, with a typical range, for a small entire apartment in six central Madrid neighbourhoods: Embajadores, Universidad, Palacio, Sol, Cortes and Justicia.

- **Input:** neighbourhood, studio or one-bedroom, guests (1 or 2), beds (1 or 2), bathrooms (1, 1.5 or 2), minimum nights (1 to 30), property type and ten true/false amenities.
- **Output:** a price in EUR and a range `{low, high}`. The price is limited to 20 to 300 EUR, the range the model was trained on.
- **Files:** `artifacts/final-model.pkl`, with `SHA256SUMS`, `prediction-range.json` (the range around the price) and `app-metadata.json` (the 19 input columns and valid values).

## How good it is

Measured by fairnight on 242 held-out listings (about 1,209 listings in total):

| | Mean absolute error | 
| --- | --- |
| LightGBM (this model) | 33.2 EUR per night |
| Baseline: median price of the neighbourhood | 36.2 EUR per night |

The model is about 3 EUR (8.4%) better than the baseline. The 80% range is about 118 EUR wide and covered 85% of the test listings. It is a reference range for a first-time host, not an exact price.

## Limits

- **Scope:** only the six neighbourhoods above, entire apartments, up to 2 guests. The API rejects anything else. The model has never seen other areas or cities.
- **Accuracy:** an error of about 33 EUR means the price is a rough guide only.
- **Time:** prices are at the September 2026 level. In fairnight's own check the price level moved by about 30 EUR in three months, and nothing here monitors that drift.
- **Bias by price:** cheap listings tend to be overestimated and expensive ones underestimated. The range has the same width for everyone.
- **Studios:** over-predicted by about 11 EUR on average.
- **Data:** public Inside Airbnb data with quoted, not realised, prices. It holds no personal or demographic attributes.

## Safety

The model is a pickle file, and pickles can run code when loaded. `src/models/predict.py` only loads it after its SHA-256 matches `artifacts/SHA256SUMS`. Use the package versions pinned in `requirements.txt`, because the model can fail to load or change results under other versions.

## Retraining

Not done here. To retrain, follow the steps in fairnight's `readme_detailed.md`, which needs the Inside Airbnb files.
