# Grupo 4 - Project Plan: Flask API + ML Model

Spanish version: [project_plan_es.md](project_plan_es.md)

We deliver a Flask API that serves the pretrained [fairnight](https://github.com/mpartovifar/fairnight) price model, deployed on Render with a public URL, for the presentation on Wednesday 9 December. Each person presents the part they built.

**Deliverables from the brief:** the repo, `requirements.txt`, step-by-step local and deployment instructions, the live URL, request and response examples, a short technical doc, the Git document, and the slides (10 minutes plus 5 of questions).

> If you use an AI assistant, give it this file, the repo structure and `docs/fairnight_usage_guide.md`. Run the tests and the app locally before opening a PR.

## Contents

1. [Start here](#start-here)
2. [How the pieces fit](#how-the-pieces-fit)
3. [Roles and tasks](#roles-and-tasks)
4. [Order of work](#order-of-work)
5. [API contract](#api-contract-proposal)
6. [Git workflow rules](#git-workflow-rules)
7. [Decisions to confirm](#decisions-to-confirm)
8. [Render access](#render-access)

## Start here

1. Find your name in the roles table and read only your own section.
2. Create your branch from an up-to-date `main` (see the Git workflow rules).
3. Do your tasks in order and run the tests before each push.
4. Open a pull request when your "Done when" line is true, and ask your reviewer.
5. After your PR is merged, write your section of `docs/git_workflow.md`.

## How the pieces fit

A request goes from the user, through Beatriz's API, to Arman's model, and back:

`user` → **Beatriz: API** (checks the input, returns errors) → **Arman: model** (`predict`, gives a price) → **Beatriz: API** (sends the JSON response) → `user`

**Arman, the model side**

- Files: `artifacts/`, `src/features/build_features.py`, `src/models/predict.py`.
- Does: checks the model file and loads it once; turns a listing into the model's columns; computes the price and range.
- Gives to Beatriz: `predict(listing)`, which returns `{"price_eur": 150, "range_eur": {"low": 98, "high": 215}}`, and `get_options()`, which returns the valid neighbourhoods (with location score), property types and amenities.
- Needs from Beatriz: a validated `listing` dict.

**Beatriz, the API side**

- Files: `config/settings.py`, `src/api/main.py`, `src/api/schemas.py`.
- Does: receives the HTTP request; validates the input; returns clear 400 and 404 errors; sends back the JSON response.
- Gives to Arman: a validated `listing` dict with the keys `neighbourhood`, `studio`, `guests`, `beds`, `bathrooms`, `min_nights`, `property_type`, `amenities`.
- Needs from Arman: `predict()` and `get_options()`.

**David, Docker, CI and deployment**

- Files: `requirements.txt`, `.env.example`, `docker/`, `.github/workflows/ci.yml`, `docs/runbook.md`.
- Does: packages the API with `artifacts/` into a Docker image; runs the tests in CI; deploys to Render.
- Uses: Beatriz's `create_app()` and Arman's `artifacts/`.
- Gives to the team: the pinned `requirements.txt`, the CI check on every PR, and the public URL.

**Ameerah, documentation and support code**

- Files: `src/utils/logging.py`, `scripts/smoke_test.py`, `README.md`, `docs/architecture.md`, `docs/git_workflow.md`, the slides.
- Does: checks the running API with the smoke test; writes the README, the architecture doc, the Git document and the slides.
- Uses: the routes in the API contract, and the others' finished work to document it.
- Gives to the team: the smoke test that David runs against the deployed URL, and the documents for the delivery.

**Shared:** `config/settings.py` reads `ARTIFACTS_DIR` from the environment (default `artifacts`), and the API starts with `gunicorn "src.api.main:create_app()"`. Only `predict.py` opens the model file, so nobody else needs to load it.

Until Arman's PR is merged, Beatriz uses a fake `predict` that returns the response shape above.

## Roles and tasks

| Role | Owner | Branch |
| --- | --- | --- |
| 1. Model and features | Arman | `feat/modelo` |
| 2. API | Beatriz | `feat/api` |
| 3. Docker, CI, deployment | David | `feat/docker` |
| 4. Documentation and support code | Ameerah | `feat/docs` |

### Arman: model and features

Branch: `feat/modelo`

1. Copy `final-model.pkl`, `SHA256SUMS`, `prediction-range.json` and `app-metadata.json` from fairnight's `models/` folder into `artifacts/`.
2. Write `src/features/build_features.py`: turn a `listing` dict into a one-row table with the model's columns, in the order listed in `app-metadata.json` (`feature_columns`). `location_score` comes from the neighbourhood, `bedrooms` and `is_studio` from `studio`, `accommodates` from `guests`, `minimum_nights` from `min_nights`. Fairnight's `build_row` in `examples/flask-api/app.py` shows the mapping.
3. Write `src/models/predict.py`: check the file's checksum against `SHA256SUMS`, load the model once with `joblib`, and expose `predict(listing)` and `get_options()` as described above. Clip the price to 20 to 300 EUR and add the range from `prediction-range.json`, as in fairnight's guide.
4. Write `tests/test_features.py` and `tests/test_predict.py`.
5. Write `docs/model_card.md`: what the model does, its limits, credit to fairnight and Inside Airbnb.

> **Done when** `predict(...)` returns a price and range for a valid input and the tests pass.
>
> **Status:** done and pushed on `feat/modelo`; waiting for Beatriz's review.

### Beatriz: API

Branch: `feat/api`

1. Write `config/settings.py`: read `ARTIFACTS_DIR` (default `artifacts`) and build paths with `pathlib`.
2. Write `src/api/main.py` with `create_app()` and the routes in the API contract below. Use a fake `predict` until Arman's `predict.py` is merged.
3. Write `src/api/schemas.py`: validate the inputs, return clear 400 and 404 errors as `{"error": "message"}`, and reject anything outside the model's scope (other neighbourhoods, more than 2 guests).
4. Write the endpoint tests in `tests/` using Flask's test client.
5. Write `docs/api_examples.md`: for each route, a `curl` request and the response, plus one 400 error example and one 404 example.

> **Done when** all routes answer locally with `flask --app "src.api.main:create_app()" run` and the tests pass.

### Ameerah: documentation and support code

Branch: `feat/docs`

1. Write `src/utils/logging.py`: one function that sets the log format and level.
2. Write `scripts/smoke_test.py`: take the base URL from `BASE_URL` (default `http://127.0.0.1:5000`) and check that `/health` returns 200, `POST /predict` with valid data returns 200, invalid data returns 400 and an unknown neighbourhood returns 404.
3. Write `README.md`, detailed and from zero to deployed (draft now, finish at the end). Sections:
    - the problem and what the model does (with credit to fairnight)
    - installation (Python 3.12, virtual environment, `pip install -r requirements.txt`)
    - running the API locally
    - running the tests
    - each route with a `curl` example (link to `docs/api_examples.md`)
    - running with Docker
    - deploying on Render (link to `docs/runbook.md`)
    - the model's limits
4. Write `docs/architecture.md`: the flow request, API, `build_features`, `predict`, model, response, with a simple diagram; the main folders; the technical decisions (pretrained model, checksum check, Render).
5. Prepare the slides (10 minutes), with Spanish on every slide, one slide each: the problem, the model and its limits, the routes with a live demo, the architecture, the deployment, the team's Git workflow. Each person presents their own part.
6. At the end, create `docs/git_workflow.md`: one section per person with their branch, commit messages (from `git log`), pull request links, who reviewed, and screenshots of the PRs. Each person writes their own section first.

> **Done when** the README steps work on a clean clone and the slides are ready.

### David: Docker, CI and deployment

Branch: `feat/docker`

You do not load the model. The API does that when it starts, from the `artifacts/` folder, so your image must contain `artifacts/`, `src/` and `config/`.

1. Write `requirements.txt`: start from fairnight's pinned `examples/flask-api/requirements.txt`, add `gunicorn` and `pytest` if missing, and keep Python 3.12. Different versions can stop the model from loading.
2. Write `.env.example` with `ARTIFACTS_DIR=artifacts`.
3. Write `docker/Dockerfile`: `python:3.12-slim`, install the requirements, copy `src/`, `config/` and `artifacts/`, then run `gunicorn "src.api.main:create_app()" --bind 0.0.0.0:$PORT`.
4. Write `docker/docker-compose.yml`: one service that builds that image and maps the port.
5. Write `.github/workflows/ci.yml`: on every push and PR, use Python 3.12, install the requirements and run `pytest`.
6. Write `docs/runbook.md`. Sections:
    - what you need (Python 3.12, Docker)
    - how to run with `docker compose up --build`
    - the environment variables
    - the step-by-step Render deployment with the settings you used
    - how to check it works (`/health` and `scripts/smoke_test.py`)
    - fixes for common failures (model fails to load, wrong Python version, service asleep)
7. Last, once `main` has the model and the API: create a Render Web Service from the GitHub repo. Build command `pip install -r requirements.txt`, start command `gunicorn "src.api.main:create_app()"`, and set the Python version to 3.12 in Render's settings. Free services sleep, so the first request can be slow.

> **Done when** the public URL answers `/health` with HTTP 200.

### Everyone

Write your own section of the Git document (your branches, commits and PRs) and present the part you built.

If David and Ameerah do not join: Arman also takes David's tasks, and Beatriz also takes Ameerah's.

## Order of work

1. Everyone starts now, each on their own branch.
2. Arman's PR merges first, so Beatriz can replace her fake prediction with the real one.
3. Beatriz's API PR merges next.
4. David deploys to Render once `main` has the model and the API.
5. Ameerah finishes the README, the slides and the Git document last.

## API contract (proposal)

| Route | Brief requirement | Returns |
| --- | --- | --- |
| `GET /health` | Service status | `{"status": "ok"}`, HTTP 200 |
| `GET /options` | Extra | Valid neighbourhoods, property types and amenities |
| `GET /neighbourhood/<name>` | Path parameter | Location score for that neighbourhood, 404 if unknown |
| `GET /predict?neighbourhood=Sol&guests=2` | Query parameters | Price and range from the query fields, 400 if invalid |
| `POST /predict` (JSON body) | JSON body | Price and range from the body, 400 if invalid |

**Inputs**

- `neighbourhood` (required): Embajadores, Universidad, Palacio, Sol, Cortes or Justicia
- `guests`: 1 or 2
- `beds`: 1 or 2
- `bathrooms`: 1, 1.5 or 2
- `studio`: true or false
- `min_nights`: 1 to 30
- `property_type`
- `amenities`: true/false flags

**Response:** `{"price_eur": 150, "range_eur": {"low": 98, "high": 215}}`

**Errors:** HTTP 400 or 404 with `{"error": "message"}`. Anything outside the model's six neighbourhoods or more than 2 guests is rejected.

## Git workflow rules

1. Clone once and set your own identity: `git clone https://github.com/arman-mygits/proyecto-productivization-grupo-4.git`, then `git config user.name "Your Name"` and `git config user.email "your@email"`.
2. Update `main` before starting: `git checkout main` and `git pull`.
3. Create your own branch and never push to `main`: `git checkout -b feat/<your-area>`.
4. Commit small and often: `git add -A` and `git commit -m "Clear message"`.
5. Push your branch: `git push -u origin feat/<your-area>`.
6. Open a pull request into `main` on GitHub; someone else approves and merges it.
7. After the merge, return to step 2.

### Who reviews whose pull request

| Author | Reviewer |
| --- | --- |
| Arman | Beatriz |
| Beatriz | Arman |
| David | Ameerah |
| Ameerah | David |

The reviewer reads the changes, checks that the "Done when" line for that task is met, runs the tests if the PR has code, and approves or asks for changes. If David and Ameerah do not join, Arman and Beatriz keep reviewing each other.

## Decisions to confirm

- [ ] Roles: Arman on model and features, Beatriz on API; who covers Docker/CI and docs.
- [ ] Deploy on Render.
- [x] Language: docs in English and Spanish; every slide includes Spanish.
- [ ] Submission date: the brief says "9 de mayo", likely a typo for 9 December; confirm with the instructor.

## Render access

Render credentials are never stored in the repo or in any document. We share them privately inside the team Slack channel.
