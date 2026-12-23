# RupeeShield

An educational UPI transaction risk-analysis dashboard, powered by Django and a bundled scikit-learn model.

The runnable Django project is in [`UPI-Fraud-Detection-main/UPI-Fraud-Detection-main`](./UPI-Fraud-Detection-main/UPI-Fraud-Detection-main/README.md). It provides a responsive dashboard, explainable transaction rules, risk probabilities, and browser-session-scoped analysis history.

> Use synthetic data only. This project is for learning and is not suitable for real payment decisions.

## Technology stack

- **Backend:** Python 3.11 and Django 5.2.
- **Fraud detection:** the bundled scikit-learn 1.2.2 model, with transparent transaction balance-consistency rules.
- **Frontend:** Django templates, HTML, CSS, JavaScript, Inter typography, and Lucide icons.
- **Data storage:** SQLite for local development; PostgreSQL can be configured with `DATABASE_URL`.
- **Deployment:** Render, Gunicorn, and WhiteNoise for production static files.

## Quick start

```powershell
cd UPI-Fraud-Detection-main/UPI-Fraud-Detection-main
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py runserver
```

Open <http://127.0.0.1:8000>. See the [architecture](./docs/ARCHITECTURE.md), [API examples](./docs/API_EXAMPLES.md), [batch CSV format](./docs/CSV_FORMAT.md), and [deployment notes](./docs/DEPLOYMENT_NOTES.md) for details.
