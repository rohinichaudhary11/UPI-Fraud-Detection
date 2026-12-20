# Model usage notes

The application loads a serialized scikit-learn pipeline and combines its output with balance-consistency rules. The two signals should be read together: the model probability is an estimate, while a rule flag explains a detected balance relationship that may need attention.

## Interpreting a response

- is_fraud is the application decision for the submitted transaction.
- probability is the estimated fraud probability returned by the pipeline.
- threshold is the probability cutoff used for the application decision (0.5 until training evaluation metadata is available).
- explanation describes whether the score met that cutoff; it does not claim a causal feature attribution.
- rule_flagged indicates whether a balance-consistency rule was triggered.
- rule_reason provides the human-readable explanation when available.
- Derived fields show the normalized values supplied to model inference.

Offline model metrics are available at `GET /metrics` after running the documented training workflow. They include test-set classification and ranking metrics and should be interpreted with the validation-selected threshold; they are not metrics from live browser-session predictions.

## Transaction time

The training dataset encodes time in hourly steps. Send `hour` (0–23) or `step` (a non-negative integer; converted to `step % 24`) for event-time inference. These fields are optional for backward compatibility. When absent, the API uses the current UTC hour; that fallback describes prediction time rather than necessarily the event time, so provide the original event time when available. `hour` and `step` cannot be combined in one request.

## Important limitations

Predictions depend on the training data and the serialized pipeline. They may not generalize to new payment products, customer populations, or fraud patterns. This repository is intended for education and experimentation, not for making unsupervised financial, account, or law-enforcement decisions.
