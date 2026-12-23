# Fraud model card

## Intended use

The bundled pipeline supports demonstrations of UPI-like transaction feature engineering and fraud-risk analysis. It is not approved for payment authorization, account suspension, or any real-world financial decision.

## Inputs

The model receives transaction type, amount, sender and receiver balances, and a time indicator. The service derives balance-change, amount-ratio, zero-balance, and night-time features.

## Limitations

Performance depends on the bundled training data and may not represent current fraud patterns, regions, products, or customer populations. Rule-based checks are transparent but are not a substitute for an independent fraud investigation.
