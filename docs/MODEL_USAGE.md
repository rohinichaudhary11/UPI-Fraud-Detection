# Model usage notes

The application loads a serialized scikit-learn pipeline and combines its output with balance-consistency rules. The two signals should be read together: the model probability is an estimate, while a rule flag explains a detected balance relationship that may need attention.

## Interpreting a response

- is_fraud is the application decision for the submitted transaction.
- probability is the estimated fraud probability returned by the pipeline.
- rule_flagged indicates whether a balance-consistency rule was triggered.
- rule_reason provides the human-readable explanation when available.
- Derived fields show the normalized values supplied to model inference.

## Important limitations

Predictions depend on the training data and the serialized pipeline. They may not generalize to new payment products, customer populations, or fraud patterns. This repository is intended for education and experimentation, not for making unsupervised financial, account, or law-enforcement decisions.
