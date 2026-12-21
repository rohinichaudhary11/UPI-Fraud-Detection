"""Input validation, rule checks, and bundled model inference."""
from datetime import datetime, timezone
from functools import lru_cache
from math import isfinite
from pathlib import Path

import joblib
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_DIR / "model" / "fraud_pipeline.pkl"
EXPECTED_FEATURES = (
    "amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest",
    "newbalanceDest", "hour", "is_night", "amount_ratio",
    "sender_balance_change", "receiver_balance_change", "orig_balance_zero",
    "dest_balance_zero", "type_TRANSFER",
)


@lru_cache(maxsize=1)
def get_model():
    try:
        model = joblib.load(MODEL_PATH)
    except (OSError, ValueError, ImportError) as exc:
        raise RuntimeError(f"Could not load the fraud model at {MODEL_PATH}: {exc}") from exc
    model_features = tuple(getattr(model, "feature_names_in_", ()))
    if model_features and model_features != EXPECTED_FEATURES:
        raise RuntimeError("The bundled fraud model has an incompatible feature schema.")
    return model


def compute_features_and_values(payload):
    if not isinstance(payload, dict):
        raise ValueError("Send transaction details as a JSON object.")
    tx_type = str(payload.get("type", "")).upper()
    if tx_type not in {"PAYMENT", "TRANSFER"}:
        raise ValueError("Transaction type must be PAYMENT or TRANSFER.")
    fields = ("amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", "newbalanceDest")
    missing = [field for field in fields if field not in payload]
    if missing:
        raise ValueError("Missing required transaction fields: " + ", ".join(missing))
    try:
        amount, old_sender, new_sender, old_receiver, new_receiver = (float(payload[key]) for key in fields)
    except (TypeError, ValueError):
        raise ValueError("Transaction amounts and balances must be valid numbers.") from None
    if not all(isfinite(value) for value in (amount, old_sender, new_sender, old_receiver, new_receiver)):
        raise ValueError("Transaction amounts and balances must be finite numbers.")
    if amount <= 0:
        raise ValueError("Transaction amount must be greater than zero.")
    if min(old_sender, new_sender, old_receiver, new_receiver) < 0:
        raise ValueError("Balances cannot be negative.")

    if "hour" in payload and "step" in payload:
        raise ValueError("Provide either hour or step, not both.")
    if "step" in payload:
        step = payload["step"]
        if isinstance(step, bool) or not isinstance(step, (int, float)) or not isfinite(step) or not float(step).is_integer() or step < 0:
            raise ValueError("Step must be a non-negative whole number.")
        hour_value = int(step) % 24
    else:
        hour_value = payload.get("hour", datetime.now(timezone.utc).hour)
    if isinstance(hour_value, bool) or not isinstance(hour_value, (int, float)) or not isfinite(hour_value) or not float(hour_value).is_integer() or not 0 <= hour_value <= 23:
        raise ValueError("Hour must be a whole number from 0 to 23.")
    hour = int(hour_value)
    sender_change = old_sender - new_sender
    receiver_change = new_receiver - old_receiver
    values = {
        "tx_type": tx_type, "amount": amount, "oldbalanceOrg": old_sender,
        "newbalanceOrig": new_sender, "oldbalanceDest": old_receiver,
        "newbalanceDest": new_receiver, "hour": hour, "is_night": int(hour < 6),
        "amount_ratio": amount / (old_sender + 1.0),
        "sender_balance_change": sender_change, "receiver_balance_change": receiver_change,
        "orig_balance_zero": int(old_sender == 0), "dest_balance_zero": int(old_receiver == 0),
        "type_TRANSFER": int(tx_type == "TRANSFER"),
    }
    frame = pd.DataFrame([[values[name] for name in EXPECTED_FEATURES]], columns=EXPECTED_FEATURES)
    return frame, values


def rule_based_checks(values):
    amount = values["amount"]
    sender_change = values["sender_balance_change"]
    receiver_change = values["receiver_balance_change"]
    if amount > values["oldbalanceOrg"]:
        return True, "amount exceeds sender available balance"
    if receiver_change > amount:
        return True, "receiver credited more than transferred amount"
    if abs(sender_change - amount) > 0.20 * amount:
        return True, "sender balance change inconsistent with amount"
    if receiver_change < 0.70 * amount:
        return True, "receiver credited significantly less than expected"
    if values["tx_type"] == "TRANSFER" and receiver_change == 0:
        return True, "receiver balance not updated"
    if abs(sender_change + receiver_change - 2 * amount) > 0.60 * amount:
        return True, "inconsistent total money movement"
    return False, ""


def analyze(payload):
    frame, values = compute_features_and_values(payload)
    flagged, reason = rule_based_checks(values)
    if flagged:
        return {"is_fraud": 1, "probability": 1.0, "rule_flagged": True, "rule_reason": reason, "features": values}
    model = get_model()
    prediction = int(model.predict(frame)[0])
    probabilities = model.predict_proba(frame)[0]
    classes = list(getattr(model, "classes_", (0, 1)))
    if 1 not in classes:
        raise RuntimeError("The loaded model does not expose a fraud class (1).")
    probability = float(probabilities[classes.index(1)])
    if not isfinite(probability) or not 0 <= probability <= 1:
        raise RuntimeError("The model returned an invalid probability.")
    return {"is_fraud": prediction, "probability": round(probability, 6), "rule_flagged": False, "rule_reason": "", "features": values}
