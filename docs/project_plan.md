# Grupo 4 - Project Plan: Flask API + ML Model

We deliver a Flask API that serves the pretrained [fairnight](https://github.com/mpartovifar/fairnight) price model, deployed on Render with a public URL, for the presentation on Wednesday 9 December. Each person presents the part they built.

Deliverables from the brief: the repo, `requirements.txt`, step-by-step local and deployment instructions, the live URL, request and response examples, a short technical doc, the Git document, and the slides (10 minutes plus 5 of questions).

> If you use an AI assistant, give it this file, the repo structure and `docs/fairnight_usage_guide.md`. Run the tests and the app locally before opening a PR.

## Roles

| Role | Owner | Branch |
| --- | --- | --- |
| 1. Model and features | Arman | `feat/modelo` |
| 2. API | Beatriz | `feat/api` |
| 3. Docker, CI, deployment | David | `feat/docker` |
| 4. Documentation and support code | Ameerah | `feat/docs` |

**Arman, model and features** (branch `feat/modelo`)

1. Copy `final-model.pkl`, `SHA256SUMS`, `prediction-range.json` and `app-metadata.json` from fairnight's `models/` folder into `artifacts/`.
2. Write `src/features/build_features.py`: turn the API input into the model's 19 columns.
3. Write `src/models/predict.py`: check the checksum, load the model once, return the price and range.
4. Write `tests/test_features.py` and `tests/test_predict.py`.
5. Write `docs/model_card.md`: what the model does, its limits, credit to fairnight and Inside Airbnb.

Done when `predict.py` returns a price and range for a valid input.

**Beatriz, API** (branch `feat/api`)

1. Write `config/settings.py`: paths and environment variables.
2. Write `src/api/main.py` with `/health`, a path-parameter route, a query-parameter route and `POST /predict`. Use a fake prediction until Arman's `predict.py` is merged.
3. Write `src/api/schemas.py`: validate inputs, return clear 400 and 404 errors, reject anything outside the model's scope.
4. Write the endpoint tests in `tests/`.
5. Write the request and response examples in `docs/`.

Done when all four routes answer locally and the tests pass.

**Ameerah, documentation and support code** (branch `feat/docs`)

1. Write `src/utils/logging.py`.
2. Write `scripts/smoke_test.py`: call each route in the API contract below and check the status codes.
3. Draft the README with the local setup steps and `docs/architecture.md`; complete both at the end.
4. Prepare the slides.
5. At the end, assemble the Git document from everyone's sections.

Done when the README steps work on a clean clone and the slides are ready.

**David, Docker, CI and deployment** (branch `feat/docker`)

1. Write `requirements.txt` pinned to fairnight's versions (Python 3.12), and `.env.example`.
2. Write `docker/Dockerfile` and `docker/docker-compose.yml`.
3. Write `.github/workflows/ci.yml`: install the requirements and run the tests.
4. Write `docs/runbook.md`: deployment steps, environment variables, fixing common failures.
5. Last: deploy to Render once `main` has the model and the API.

Done when the public URL answers `/health` with HTTP 200.

**Everyone:** write your own section of the Git document (your branches, commits and PRs) and present the part you built.

If David and Ameerah do not join: Arman also takes David's tasks, and Beatriz also takes Ameerah's.

**Order of work**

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

Inputs: `neighbourhood` (required), `guests`, `beds`, `bathrooms`, `studio`, `min_nights`, `property_type`, `amenities`. Response: `{"price_eur": 150, "range_eur": {"low": 98, "high": 215}}`. Errors: HTTP 400 or 404 with `{"error": "message"}`. Anything outside the model's six neighbourhoods or more than 2 guests is rejected.

## Git workflow rules

1. Clone once and set your own identity: `git clone https://github.com/arman-mygits/proyecto-productivization-grupo-4.git`, then `git config user.name "Your Name"` and `git config user.email "your@email"`.
2. Update `main` before starting: `git checkout main` and `git pull`.
3. Create your own branch and never push to `main`: `git checkout -b feat/<your-area>`.
4. Commit small and often: `git add -A` and `git commit -m "Clear message"`.
5. Push your branch: `git push -u origin feat/<your-area>`.
6. Open a pull request into `main` on GitHub; someone else approves and merges it.
7. After the merge, return to step 2.

## Decisions to confirm

- [ ] Roles: Arman on model and features, Beatriz on API; who covers Docker/CI and tests/docs.
- [ ] Deploy on Render.
- [ ] Language of docs and slides.
- [ ] Submission date: the brief says "9 de mayo", likely a typo for 9 December; confirm with the instructor.
