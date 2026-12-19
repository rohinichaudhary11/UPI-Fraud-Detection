# API examples

The Flask service exposes a small JSON API for health checks and transaction screening. These examples use synthetic values.

## Check service readiness

```bash
curl http://127.0.0.1:5000/health
```

The response reports whether the application and serialized model are ready. Use this endpoint first when diagnosing a local or deployed instance.

## Submit a transaction

```bash
curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "type": "TRANSFER",
    "amount": 100,
    "oldbalanceOrg": 500,
    "newbalanceOrig": 400,
    "oldbalanceDest": 200,
    "newbalanceDest": 300
  }'
```

The prediction response includes the fraud decision, estimated probability, balance-rule status, an explanation when a rule is triggered, and the derived features used for inference.

### Supplying transaction time

The training data represents time as hourly `step` values. For reproducible inference, callers may optionally provide either `hour` (an integer from `0` through `23`) or a non-negative whole-number `step`; the service derives `hour` as `step % 24`. Do not send both. If neither is provided, the service uses the current UTC hour, which is a fallback and may not match the transaction's actual time.

```json
{
  "type": "TRANSFER",
  "amount": 100,
  "oldbalanceOrg": 500,
  "newbalanceOrig": 400,
  "oldbalanceDest": 200,
  "newbalanceDest": 300,
  "step": 25
}
```

This example derives `hour: 1` and `is_night: 1`.

### Error responses

- `400` — malformed or invalid transaction fields.
- `415` — request is not sent as `application/json`.
- `500` — inference failed; details are recorded in the server log rather than returned to the caller.
- `/health` returns `503` if the model is unavailable.

## Common checks

- Confirm that all six transaction fields are present.
- Send numeric values for balances and amount.
- Use finite, non-negative values.
- Check the application logs if `/health` reports that the model is unavailable.

These examples are for development and education only. Do not send real customer or payment information to an unprotected local or demo deployment.
