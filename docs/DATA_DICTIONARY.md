# Transaction data dictionary

| Field | Meaning |
| --- | --- |
| `type` | Transaction category used by the model (`PAYMENT` or `TRANSFER`) |
| `amount` | Amount sent in the transaction |
| `oldbalanceOrg` / `newbalanceOrig` | Sender balance before and after the transaction |
| `oldbalanceDest` / `newbalanceDest` | Receiver balance before and after the transaction |
| `hour` | Hour of day used to derive the night-time feature |
| `step` | Optional sequential time step, converted to an hour |
| `probability` | Model-estimated fraud probability between 0 and 1 |
| `rule_flagged` | Whether a transparent balance-consistency rule flagged the input |
