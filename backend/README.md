# DaurComm API

FastAPI application package for the DaurComm Intelligence Platform.

## Local setup

From this directory:

```bash
python -m venv .venv
# Activate the environment, then:
pip install -e ".[dev]"
uvicorn daurcomm_api.main:app --reload --app-dir src
```

The readiness endpoint requires PostgreSQL. The liveness endpoint only verifies that the API process responds.

## Checks

```bash
ruff check src tests
pytest
```
