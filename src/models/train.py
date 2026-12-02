"""Training is not performed in this project.

The model used by the API is pretrained and comes from the open-source
fairnight project (https://github.com/mpartovifar/fairnight, MIT licence).
Its data comes from Inside Airbnb (CC BY 4.0).

To retrain it, follow the steps in fairnight's readme_detailed.md
(`python -m src.data_processing` and `python -m src.training` there).
The resulting files go in `artifacts/`.
"""
