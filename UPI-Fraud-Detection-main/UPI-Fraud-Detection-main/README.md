# RupeeShield

RupeeShield is an educational UPI transaction risk-analysis dashboard. It combines the repository's bundled scikit-learn pipeline with transparent balance-consistency rules and a Django-powered interface.

## What it includes

- Transaction risk prediction for `PAYMENT` and `TRANSFER` examples.
- A risk probability, rule flag, and short explanation for each analysis.
- Batch CSV analysis for up to 100 transactions, with row-level validation and downloadable results.
- A responsive dashboard with session-isolated history, search/filter, theme toggle, and CSV export.
- Django Admin access to review stored demo analyses.
- JSON endpoints at `/health`, `/predict`, `/api/batch-predict`, and `/api/transactions`.

> **Educational demo:** RupeeShield is not a bank decision system and must not be used to authorize or block real payments. Use synthetic transaction data only. Session isolation is a demo convenience, not an identity or production-grade access-control system.

## Local setup

The model artifact was serialized with scikit-learn 1.2.2. Use Python 3.11 and the included pinned ML dependencies.

```powershell
cd UPI-Fraud-Detection-main/UPI-Fraud-Detection-main
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py runserver
```

Open <http://127.0.0.1:8000>. On Windows, `run_local.bat` performs the migrations and starts the development server.

## API

`POST /predict` accepts JSON with `type`, `amount`, `oldbalanceOrg`, `newbalanceOrig`, `oldbalanceDest`, and `newbalanceDest`. Optional event time can be provided as either an integer `hour` from 0–23 or a non-negative whole-number `step` (not both). Successful responses retain the original contract: `is_fraud`, `probability`, `rule_flagged`, `rule_reason`, and computed `features`.

`POST /api/batch-predict` accepts a multipart CSV upload with those transaction columns. It accepts up to 100 rows and 1 MB per file, reports invalid rows individually, ignores unrelated columns such as identifiers or labels, and stores successful analyses in the current browser session.

`GET /api/transactions` returns the latest 100 analyses for the current browser session. `DELETE /api/transactions` clears only that session's history and requires Django's CSRF token. `/health` checks whether the bundled model can be loaded.

## Deployment

Render configuration is in the repository-root `render.yaml`. It collects static files during the build, runs migrations before Gunicorn, serves static files with WhiteNoise, and supports PostgreSQL through `DATABASE_URL`. For another host, install `requirements.txt`, set a unique `DJANGO_SECRET_KEY`, set `DJANGO_ALLOWED_HOSTS`, run `python manage.py migrate` and `python manage.py collectstatic --noinput`, then launch `gunicorn rupeeshield.wsgi:application`.

See [deployment notes](../../docs/DEPLOYMENT_NOTES.md), [API examples](../../docs/API_EXAMPLES.md), and [security and privacy notes](../../docs/SECURITY_AND_PRIVACY.md).