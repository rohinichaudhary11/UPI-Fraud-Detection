# Model training and evaluation

The bundled pipeline is an educational screening example, not a production fraud-control system. From the nested application directory, train and compare the available classifiers:

```powershell
cd UPI-Fraud-Detection-main/UPI-Fraud-Detection-main
python train_model.py --recall-target 0.80
```

The script makes chronological 70%/15%/15% partitions using the dataset's `step`, so the test set contains later transactions and is never used to choose the fraud-recall threshold. Each partition must contain both classes. Validation chooses a probability cutoff to meet the requested fraud-recall target; the untouched test partition reports accuracy, precision, recall, F1, ROC-AUC, average precision, and a 2×2 confusion matrix. Feature construction excludes account identifiers and `isFlaggedFraud`. XGBoost is evaluated only if installed; Random Forest and Logistic Regression use the existing pinned requirements.

Training writes the selected pipeline and `model/evaluation.json`. The application uses the selected validation threshold and exposes offline diagnostics at `GET /metrics`. If no evaluation report exists, inference falls back to a 0.5 threshold. The score is a model estimate, not a guarantee; rules can independently flag balance inconsistencies.

Run tests from the same directory:

```powershell
python -m unittest discover -s tests -v
```
