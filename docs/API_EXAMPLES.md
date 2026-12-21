# API examples

RupeeShield's Django backend exposes JSON health and screening endpoints. These examples use synthetic values only. Browser requests to `POST /predict` should include the Django `csrftoken` cookie and an `X-CSRFToken` header; the dashboard does this automatically.

## Check service readiness

```bash
curl http://127.0.0.1:8000/health
```

The response reports whether the application and serialized model are ready.

## Submit a transaction

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: <csrftoken cookie value>" \
  -b "csrftoken=<csrftoken cookie value>" \
  -d '{
    "type": "TRANSFER",
    "amount": 100,
    "oldbalanceOrg": 500,
    "newbalanceOrig": 400,
    "oldbalanceDest": 200,
    "newbalanceDest": 300
  }'
```

The prediction response includes the fraud decision, estimated probability, balance-rule status, an explanation when a rule is triggered, and the derived features used for inference. A successful prediction is added to the current Django browser session's history.

Optional transaction time can be supplied as `hour` (integer 0–23) or non-negative whole-number `step`, but not both. Without either, the current UTC hour is used.

`GET /api/transactions` returns summary metrics and up to 100 recent analyses for the current session. `DELETE /api/transactions` clears that session's history and requires CSRF protection.

### Error responses

- `400` — malformed JSON or invalid transaction fields.
- `403` — CSRF check failed for a browser/session write.
- `415` — request is not sent as `application/json`.
- `500` — inference failed; details are recorded in the server log.
- `/health` returns `503` if the model is unavailable.

These examples are for development and education only. Do not send real customer or payment information to an unprotected local or demo deployment.