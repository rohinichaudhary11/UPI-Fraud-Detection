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

## Common checks

- Confirm that all six transaction fields are present.
- Send numeric values for balances and amount.
- Use finite, non-negative values.
- Check the application logs if `/health` reports that the model is unavailable.

These examples are for development and education only. Do not send real customer or payment information to an unprotected local or demo deployment.
