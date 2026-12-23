# API smoke tests

After starting the server, verify the service with these read-only checks:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/api/transactions
```

The health response should report `model_loaded: true`. The history endpoint should return an empty summary before the first analysis in a new browser session.
