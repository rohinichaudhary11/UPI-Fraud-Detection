# Local validation checklist

Use this short checklist before sharing a change or demo.

## Environment

- [ ] Python 3.11 is selected.
- [ ] Dependencies are installed from the pinned requirements.txt.
- [ ] No secrets, real transaction records, or generated private artifacts are staged for commit.

## Application

- [ ] python app.py starts without an import or model-loading error.
- [ ] GET /health responds successfully.
- [ ] The browser form accepts a valid synthetic transaction.
- [ ] Missing, negative, malformed, and non-finite values are rejected clearly.
- [ ] The JSON response contains a decision and probability.
- [ ] `/health` reports `model_loaded: true` after startup.
- [ ] `/metrics` returns offline test diagnostics after running `train_model.py` (or an unavailable message when no evaluation report has been generated).
- [ ] `python -m unittest discover -s tests -v` passes in the pinned Python 3.11 environment.
- [ ] Training reports include confusion matrix, precision, recall, F1, ROC-AUC, and average precision.
- [ ] A request using `hour` or `step` reports the expected derived hour.
- [ ] Requests with a non-JSON content type receive `415`; invalid values receive `400`.
- [ ] `/health` reports `model_loaded: true` after startup.
- [ ] A request using `hour` or `step` reports the expected derived hour.
- [ ] Requests with a non-JSON content type receive `415`; invalid values receive `400`.

## Documentation

- [ ] Any endpoint or setup change is reflected in the README.
- [ ] Examples use synthetic values.
- [ ] Pinned dependency versions remain unchanged unless the change is explicitly about dependency maintenance.
