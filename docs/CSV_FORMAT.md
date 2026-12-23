# Batch CSV format

The `/api/batch-predict` endpoint accepts a UTF-8 CSV upload with a header row. These columns are required:

| Column | Description |
| --- | --- |
| `type` | `PAYMENT` or `TRANSFER` |
| `amount` | Positive transaction amount |
| `oldbalanceOrg` / `newbalanceOrig` | Sender balance before and after the transaction |
| `oldbalanceDest` / `newbalanceDest` | Receiver balance before and after the transaction |

The optional `hour` column is an integer from 0 through 23. `step` may be used instead and is converted to an hour modulo 24. A file is limited to 1 MB and 100 transaction rows. Invalid rows are reported individually while valid rows continue to be analyzed.
