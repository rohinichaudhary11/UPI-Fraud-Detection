# RupeeShield architecture

## Request flow

1. Django serves the dashboard template and protects browser writes with the built-in CSRF middleware.
2. `POST /predict` validates the JSON transaction, derives the model's 13 features, and applies balance-consistency rules.
3. Transactions that pass those rules are scored by the bundled scikit-learn pipeline. Rule flags are returned with a clear reason and a 100% risk score.
4. The response is stored as a `TransactionAnalysis` for the caller's Django session and returned in the original prediction response shape.
5. The dashboard requests `GET /api/transactions` for session-scoped history and summary counts; `DELETE` clears only that session's demo history.

## Technology choices

- **Django** provides routing, request/response handling, sessions, CSRF protection, migrations, and the admin site.
- **Pandas and scikit-learn** preserve the existing model's expected feature-frame and inference pipeline.
- **SQLite** is the default for local learning. **PostgreSQL** can be enabled with `DATABASE_URL` for a persistent deployment.
- **WhiteNoise and Gunicorn** serve collected static files and run the WSGI app on Render.
- The dashboard remains plain HTML, CSS, and JavaScript so it can use same-origin Django endpoints without a separate frontend build or CORS configuration.

## Privacy and limits

Analyses are partitioned by Django session key, not by authenticated user identity. This is suitable only for a synthetic-data demo. Session history is not a substitute for authentication, retention controls, encryption strategy, or an audited production access model. The bundled model and heuristic rules are educational and must not be used to authorize real payments.
