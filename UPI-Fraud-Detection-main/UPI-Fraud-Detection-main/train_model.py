"""Train and evaluate leakage-conscious fraud classifiers.

Run from this directory with ``python train_model.py``. XGBoost is evaluated
when installed; it is deliberately optional so the deployed app stays small.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score,
                             confusion_matrix, f1_score, precision_score,
                             precision_recall_curve, recall_score, roc_auc_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "datatset" / "PS_20174392719_1491204439457_log.csv"
MODEL_PATH = ROOT / "model" / "fraud_pipeline.pkl"
METRICS_PATH = ROOT / "model" / "evaluation.json"
FEATURES = ["amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest",
            "newbalanceDest", "hour", "is_night", "amount_ratio",
            "sender_balance_change", "receiver_balance_change",
            "orig_balance_zero", "dest_balance_zero", "type_TRANSFER"]


def make_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Build inference-compatible features without IDs or target-derived data."""
    data = frame.copy()
    data = data.loc[data["type"].isin(["TRANSFER", "PAYMENT"])].copy()
    data["hour"] = data["step"] % 24
    data["is_night"] = (data["hour"] < 6).astype("int8")
    data["amount_ratio"] = data["amount"] / (data["oldbalanceOrg"] + 1.0)
    data["sender_balance_change"] = data["oldbalanceOrg"] - data["newbalanceOrig"]
    data["receiver_balance_change"] = data["newbalanceDest"] - data["oldbalanceDest"]
    data["orig_balance_zero"] = (data["oldbalanceOrg"] == 0).astype("int8")
    data["dest_balance_zero"] = (data["oldbalanceDest"] == 0).astype("int8")
    data["type_TRANSFER"] = (data["type"] == "TRANSFER").astype("int8")
    return data[FEATURES]


def metrics(y_true, scores, threshold: float) -> dict:
    scores = np.asarray(scores, dtype=float)
    y_true = np.asarray(y_true, dtype=int)
    predicted = (scores >= threshold).astype(int)
    matrix = confusion_matrix(y_true, predicted, labels=[0, 1])
    return {"threshold": float(threshold), "accuracy": float(accuracy_score(y_true, predicted)),
            "precision": float(precision_score(y_true, predicted, zero_division=0)),
            "recall": float(recall_score(y_true, predicted, zero_division=0)),
            "f1": float(f1_score(y_true, predicted, zero_division=0)),
            "roc_auc": float(roc_auc_score(y_true, scores)),
            "average_precision": float(average_precision_score(y_true, scores)),
            "confusion_matrix": matrix.tolist()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA_PATH)
    parser.add_argument("--recall-target", type=float, default=0.80,
                        help="minimum validation fraud recall used to choose threshold")
    args = parser.parse_args()
    if not 0 < args.recall_target <= 1:
        parser.error("--recall-target must be in (0, 1]")
    raw = pd.read_csv(args.data)
    X, y = make_features(raw), raw.loc[raw["type"].isin(["TRANSFER", "PAYMENT"]), "isFraud"].astype(int)
    # Split chronologically by source step. IDs and isFlaggedFraud are excluded;
    # neither later transactions nor the final test partition inform training
    # or threshold selection.
    steps = raw.loc[X.index, "step"]
    first_cut, second_cut = steps.quantile([.70, .85]).tolist()
    train_mask, valid_mask = steps <= first_cut, (steps > first_cut) & (steps <= second_cut)
    test_mask = steps > second_cut
    partitions = [(X.loc[mask], y.loc[mask]) for mask in (train_mask, valid_mask, test_mask)]
    if any(labels.nunique() < 2 for _, labels in partitions):
        raise ValueError("Chronological train/validation/test partitions must each contain both classes.")
    (X_train, y_train), (X_valid, y_valid), (X_test, y_test) = partitions
    candidates = {
        "random_forest": RandomForestClassifier(n_estimators=250, min_samples_leaf=2,
            class_weight="balanced_subsample", n_jobs=-1, random_state=42),
        "logistic_regression": Pipeline([("scale", StandardScaler()),
            ("model", LogisticRegression(max_iter=1500, class_weight="balanced", random_state=42))]),
    }
    try:
        from xgboost import XGBClassifier
        negatives, positives = np.bincount(y_train)
        candidates["xgboost"] = XGBClassifier(n_estimators=250, max_depth=6,
            learning_rate=.08, subsample=.85, colsample_bytree=.85,
            scale_pos_weight=negatives / positives, eval_metric="logloss",
            n_jobs=-1, random_state=42)
    except ImportError:
        pass

    results, fitted = {}, {}
    for name, estimator in candidates.items():
        estimator.fit(X_train, y_train)
        valid_scores = estimator.predict_proba(X_valid)[:, 1]
        # Lowest threshold satisfying target recall (therefore maximizing precision
        # among candidate score cutoffs with that recall).
        _, recalls, thresholds = precision_recall_curve(y_valid, valid_scores)
        thresholds = np.r_[0.0, thresholds]
        valid_metrics = [(metrics(y_valid, valid_scores, t), t) for t in thresholds]
        eligible = [(m, t) for m, t in valid_metrics if m["recall"] >= args.recall_target]
        chosen, threshold = max(eligible or valid_metrics,
                                key=lambda item: (item[0]["precision"], item[0]["f1"]))
        test_scores = estimator.predict_proba(X_test)[:, 1]
        results[name] = {"validation": chosen, "test": metrics(y_test, test_scores, threshold)}
        fitted[name] = estimator
        print(f"{name}: test {json.dumps(results[name]['test'], sort_keys=True)}")

    selected = max(results, key=lambda name: (results[name]["validation"]["f1"],
                                               results[name]["validation"]["precision"]))
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(fitted[selected], MODEL_PATH)
    METRICS_PATH.write_text(json.dumps({"selected_model": selected,
        "selected_threshold": results[selected]["validation"]["threshold"], "features": FEATURES,
        "recall_target": args.recall_target, "models": results}, indent=2), encoding="utf-8")
    print(f"Saved {selected} to {MODEL_PATH}; metrics to {METRICS_PATH}")


if __name__ == "__main__":
    main()
