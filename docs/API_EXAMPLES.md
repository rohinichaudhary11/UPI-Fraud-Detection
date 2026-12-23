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

## Analyze a CSV batch

The dashboard offers a downloadable CSV template. The same endpoint can be used from a command line:

```bash
curl -X POST http://127.0.0.1:8000/api/batch-predict \
  -H "X-CSRFToken: <csrftoken cookie value>" \
  -b "csrftoken=<csrftoken cookie value>" \
  -F "file=@transactions.csv"
```

The CSV requires `type`, `amount`, `oldbalanceOrg`, `newbalanceOrig`, `oldbalanceDest`, and `newbalanceDest`. Optional event time is `hour` (0–23) or `step` (non-negative whole number), but not both on a row. Up to 100 transaction rows and 1 MB are accepted. Each response result includes its CSV row number; invalid rows include an `error`, while valid predictions are saved to the current session. Other columns are ignored.

### Error responses

- `400` — malformed JSON or invalid transaction fields.
- `403` — CSRF check failed for a browser/session write.
- `415` — unsupported content type for a JSON prediction or CSV upload.
- `413` — uploaded CSV exceeds the 1 MB limit.
- `500` — inference failed; details are recorded in the server log.
- `/health` or batch inference returns `503` if the model is unavailable.

These examples are for development and education only. Do not send real customer or payment information to an unprotected local or demo deployment.