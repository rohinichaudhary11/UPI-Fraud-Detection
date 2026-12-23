# Testing

Run checks from `UPI-Fraud-Detection-main/UPI-Fraud-Detection-main`:

```powershell
python manage.py check
python manage.py test
```

The tests use Django's isolated test database. API tests cover request validation, session scoping, batch limits, and model-backed responses. Keep model inference patched in unit tests unless the bundled pipeline itself is the subject of the test.
