# app.py
from pathlib import Path
from math import isfinite
import os
import json
from threading import Timer
import webbrowser

from flask import Flask, request, jsonify, render_template
import joblib
import pandas as pd
from datetime import datetime, timezone

app = Flask(__name__)
PROJECT_DIR = Path(__file__).resolve().parent

# Load the pipeline once at startup and fail with a useful message when the
# serialized artifact is missing or incompatible with the pinned dependencies.
MODEL_PATH = PROJECT_DIR / "model" / "fraud_pipeline.pkl"
METRICS_PATH = PROJECT_DIR / "model" / "evaluation.json"
try:
    pipe = joblib.load(MODEL_PATH)
except (OSError, ValueError, ImportError) as exc:
    raise RuntimeError(f"Could not load fraud model at {MODEL_PATH}: {exc}") from exc

EXPECTED_FEATURES = (
    "amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest",
    "newbalanceDest", "hour", "is_night", "amount_ratio",
    "sender_balance_change", "receiver_balance_change", "orig_balance_zero",
    "dest_balance_zero", "type_TRANSFER",
)
MODEL_FEATURES = tuple(getattr(pipe, "feature_names_in_", ()))
if MODEL_FEATURES and MODEL_FEATURES != EXPECTED_FEATURES:
    raise RuntimeError(
        "The loaded fraud model expects a different feature schema. "
        "Use the model artifact and pinned requirements shipped with this project."
    )
try:
    evaluation = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    FRAUD_THRESHOLD = float(evaluation.get("selected_threshold", 0.5))
    if not isfinite(FRAUD_THRESHOLD) or not 0 <= FRAUD_THRESHOLD <= 1:
        raise ValueError("threshold outside [0, 1]")
except FileNotFoundError:
    evaluation = {}
    FRAUD_THRESHOLD = float(os.environ.get("FRAUD_THRESHOLD", "0.5"))
except (OSError, ValueError, json.JSONDecodeError) as exc:
    raise RuntimeError(f"Could not read model evaluation metadata: {exc}") from exc


# ---------------------------------------------------------
# Feature computation
# ---------------------------------------------------------
def compute_features_and_values(payload: dict):
    if not isinstance(payload, dict):
        raise ValueError("Send transaction details as a JSON object.")

    tx_type = str(payload.get("type", "")).upper()
    if tx_type not in {"PAYMENT", "TRANSFER"}:
        raise ValueError("Transaction type must be PAYMENT or TRANSFER.")

    required_fields = (
        "amount",
        "oldbalanceOrg",
        "newbalanceOrig",
        "oldbalanceDest",
        "newbalanceDest",
    )
    missing_fields = [field for field in required_fields if field not in payload]
    if missing_fields:
        raise ValueError("Missing required transaction fields: " + ", ".join(missing_fields))

    try:
        amount, oldbalanceOrg, newbalanceOrig, oldbalanceDest, newbalanceDest = (
            float(payload[field]) for field in required_fields
        )
    except (TypeError, ValueError):
        raise ValueError("Transaction amounts and balances must be valid numbers.") from None

    if not all(isfinite(value) for value in (amount, oldbalanceOrg, newbalanceOrig, oldbalanceDest, newbalanceDest)):
        raise ValueError("Transaction amounts and balances must be finite numbers.")
    if amount <= 0:
        raise ValueError("Transaction amount must be greater than zero.")
    if min(oldbalanceOrg, newbalanceOrig, oldbalanceDest, newbalanceDest) < 0:
        raise ValueError("Balances cannot be negative.")

    # Dataset time is represented as an hour-of-day (step % 24). Allow callers
    # with event time to supply `hour`; otherwise retain a UTC fallback.
    if "hour" in payload and "step" in payload:
        raise ValueError("Provide either hour or step, not both.")
    if "hour" in payload:
        hour_value = payload["hour"]
    elif "step" in payload:
        step_value = payload["step"]
        if isinstance(step_value, bool) or not isinstance(step_value, (int, float)) or not isfinite(step_value) or not float(step_value).is_integer() or step_value < 0:
            raise ValueError("Step must be a non-negative whole number.")
        hour_value = int(step_value) % 24
    else:
        hour_value = datetime.now(timezone.utc).hour
    if isinstance(hour_value, bool) or not isinstance(hour_value, (int, float)) or not isfinite(hour_value) or not float(hour_value).is_integer() or not 0 <= hour_value <= 23:
        raise ValueError("Hour must be a whole number from 0 to 23.")
    hour = int(hour_value)
    is_night = 1 if hour < 6 else 0
    amount_ratio = amount / (oldbalanceOrg + 1.0)

    sender_balance_change = oldbalanceOrg - newbalanceOrig
    receiver_balance_change = newbalanceDest - oldbalanceDest

    orig_balance_zero = 1 if oldbalanceOrg == 0 else 0
    dest_balance_zero = 1 if oldbalanceDest == 0 else 0
    type_TRANSFER = 1 if tx_type == "TRANSFER" else 0

    features = [
        amount,
        oldbalanceOrg,
        newbalanceOrig,
        oldbalanceDest,
        newbalanceDest,
        hour,
        is_night,
        amount_ratio,
        sender_balance_change,
        receiver_balance_change,
        orig_balance_zero,
        dest_balance_zero,
        type_TRANSFER
    ]

    vals = {
        "tx_type": tx_type,
        "amount": amount,
        "oldbalanceOrg": oldbalanceOrg,
        "newbalanceOrig": newbalanceOrig,
        "oldbalanceDest": oldbalanceDest,
        "newbalanceDest": newbalanceDest,
        "hour": hour,
        "is_night": is_night,
        "amount_ratio": amount_ratio,
        "sender_balance_change": sender_balance_change,
        "receiver_balance_change": receiver_balance_change,
        "orig_balance_zero": orig_balance_zero,
        "dest_balance_zero": dest_balance_zero,
        "type_TRANSFER": type_TRANSFER
    }

    feature_names = MODEL_FEATURES or EXPECTED_FEATURES
    X = pd.DataFrame([features], columns=feature_names)
    return X, vals


# ---------------------------------------------------------
# Rule-Based Fraud Checks
# ---------------------------------------------------------
def rule_based_checks(v):

    amount = v["amount"]
    sender_change = v["sender_balance_change"]
    receiver_change = v["receiver_balance_change"]
    oldbalanceOrg = v["oldbalanceOrg"]
    tx_type = v["tx_type"]

    if amount <= 0:
        return False, ""

    # ----------------------------------------------
    # NEW RULE A: Amount cannot exceed sender balance
    # ----------------------------------------------
    if amount > oldbalanceOrg:
        return True, "amount exceeds sender available balance"

    # ----------------------------------------------
    # NEW RULE B: Receiver cannot get MORE than amount
    # ----------------------------------------------
    if receiver_change > amount:
        return True, "receiver credited more than transferred amount"

    # -------------------------
    # Rule 1: Sender loses ≈ amount (±20%)
    # -------------------------
    if abs(sender_change - amount) > 0.20 * amount:
        return True, "sender balance change inconsistent with amount"

    # -------------------------
    # Rule 2: Receiver gets enough credit (>=70%)
    # -------------------------
    if receiver_change < 0.70 * amount:
        return True, "receiver credited significantly less than expected"

    # -------------------------
    # Rule 3: Receiver got zero in TRANSFER
    # -------------------------
    if tx_type == "TRANSFER" and receiver_change == 0:
        return True, "receiver balance not updated"

    # -------------------------
    # Rule 4: total movement should be ≈ 2 × amount (±30%)
    # -------------------------
    total_movement = sender_change + receiver_change
    expected_total = 2 * amount

    if abs(total_movement - expected_total) > 0.30 * expected_total:
        return True, "inconsistent total money movement"

    return False, ""


# ---------------------------------------------------------
# Routes
# ---------------------------------------------------------
@app.route('/')
def home():
    return render_template('index.html')


@app.route("/health")
def health():
    model_loaded = pipe is not None and callable(getattr(pipe, "predict", None))
    return jsonify({"status": "ok" if model_loaded else "unavailable", "model_loaded": model_loaded}), (200 if model_loaded else 503)


@app.route("/metrics")
def model_metrics():
    """Expose offline validation/test diagnostics, never live transaction labels."""
    if not evaluation:
        return jsonify({"available": False, "message": "Run train_model.py to generate evaluation metrics."})
    return jsonify({"available": True, "selected_model": evaluation.get("selected_model"),
                    "threshold": FRAUD_THRESHOLD, "metrics": evaluation.get("models", {})})


@app.route("/predict", methods=["POST"])
def predict():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json."}), 415
    try:
        payload = request.get_json(silent=True)
        if payload is None:
            raise ValueError("Send transaction details as a JSON object.")

        X, vals = compute_features_and_values(payload)

        # Rule-based fraud check
        flagged, reason = rule_based_checks(vals)

        if flagged:
            return jsonify({
                "is_fraud": 1,
                "probability": 1.0,
                "rule_flagged": True,
                "rule_reason": reason,
                "features": vals
            })

        # ML prediction
        probabilities = pipe.predict_proba(X)[0]
        classes = list(getattr(pipe, "classes_", (0, 1)))
        fraud_index = classes.index(1) if 1 in classes else None
        if fraud_index is None:
            raise RuntimeError("The loaded model does not expose a fraud class (1).")
        proba = float(probabilities[fraud_index])
        if not isfinite(proba) or not 0 <= proba <= 1:
            raise RuntimeError("The model returned an invalid probability.")
        pred = int(proba >= FRAUD_THRESHOLD)

        return jsonify({
            "is_fraud": pred,
            "probability": round(proba, 6),
            "threshold": FRAUD_THRESHOLD,
            "explanation": "Fraud-risk score meets the configured review threshold." if pred else "Fraud-risk score is below the configured review threshold.",
            "rule_flagged": False,
            "rule_reason": "",
            "features": vals
        })

    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error": "Prediction could not be completed."}), 500


# ---------------------------------------------------------
# Start Server
# ---------------------------------------------------------
if __name__ == "__main__":
    if os.environ.get("OPEN_BROWSER") == "1":
        Timer(1.0, lambda: webbrowser.open("http://127.0.0.1:5000")).start()
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5000")),
        debug=False,
    )
