# DeepFabric <> VNR | December 2026 Build | Analytics Engineer | Starter repository

MySQL 8 and a FastAPI service, wired together with Docker Compose, plus scripts to load your data and run your SQL.
Nothing here is specific to your problem: your brief and `contract.json` say what to build.

## Layout

| Path | Contents |
| --- | --- |
| `data/` | Unzip your dataset here. Ignored by git. |
| `scripts/load_data.py` | Loads every CSV in `data/` into MySQL as `raw_<file>` tables, all columns as text. |
| `scripts/run_sql.py` | Runs `sql/staging/`, then `sql/marts/`, then each `sql/kpi_*.sql`. |
| `sql/` | Your SQL. See `sql/README.md`. |
| `notebooks/` | Your analysis and modelling. |
| `predictions/` | Your predictions file. |
| `api/` | The FastAPI service (port 8080, prefix `/api/v1`). Your model files go in `api/app/model/`. |
| `tests/public/` | Smoke tests for the running stack. |
| `docs/` | Screenshots. |

## Running

```
docker compose up --build -d
pip install -r scripts/requirements.txt
python scripts/load_data.py
python scripts/run_sql.py
```

- API health: http://localhost:8080/api/v1/healthz
- API docs: http://localhost:8080/docs
- MySQL: localhost:3307 (not 3306, so it does not clash with a MySQL already installed on your machine), user `root`, password `root`, database `analytics`. In MySQL Workbench: new connection, host 127.0.0.1, port 3307.

After changing the API, rebuild it: `docker compose up --build -d api`.

## Responses

Use the helpers in `api/app/core/responses.py` so every endpoint answers in the same shape:

- success: `{"data": ..., "statusCode": 200, "message": "SUCCESS"}`
- error: `{"statusCode": 400, "message": "SOME_CODE"}` (the code is your choice)

The API can read MySQL through `api/app/core/db.py` (`query(...)`, `query_file(...)`).

## Tests

```
pip install -r tests/requirements.txt
pytest tests/public -q
CONTRACT=path/to/contract.json pytest tests/public -q    # also checks every route in your contract exists
```

API unit tests: `cd api && pip install -r requirements.txt && pytest -q`.

## How we run your project

On a clean machine: `docker compose up --build -d`, then `python scripts/load_data.py` with our copy of your data,
then `python scripts/run_sql.py`, then our tests against the API. Keep those three commands working.
