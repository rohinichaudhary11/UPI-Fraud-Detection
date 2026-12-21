import json
import logging
from decimal import Decimal

from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .models import TransactionAnalysis
from .services import analyze, get_model

logger = logging.getLogger(__name__)


@require_GET
def home(request):
    return render(request, "index.html")


@require_GET
def health(request):
    try:
        model = get_model()
        loaded = callable(getattr(model, "predict", None))
    except RuntimeError:
        logger.exception("Fraud model is unavailable")
        loaded = False
    return JsonResponse({"status": "ok" if loaded else "unavailable", "model_loaded": loaded}, status=200 if loaded else 503)


@require_POST
def predict(request):
    if "application/json" not in request.headers.get("Content-Type", ""):
        return JsonResponse({"error": "Content-Type must be application/json."}, status=415)
    try:
        payload = json.loads(request.body)
        result = analyze(payload)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Send transaction details as a valid JSON object."}, status=400)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    except Exception:
        logger.exception("RupeeShield prediction failed")
        return JsonResponse({"error": "Prediction could not be completed."}, status=500)

    if request.session.session_key is None:
        request.session.create()
    values = result["features"]
    TransactionAnalysis.objects.create(
        session_key=request.session.session_key,
        transaction_type=values["tx_type"],
        amount=Decimal(str(values["amount"])).quantize(Decimal("0.01")),
        is_fraud=bool(result["is_fraud"]), probability=result["probability"],
        rule_flagged=result["rule_flagged"], rule_reason=result["rule_reason"],
    )
    return JsonResponse(result)


@require_http_methods(["GET", "DELETE"])
def transactions(request):
    session_key = request.session.session_key
    if request.method == "DELETE":
        if session_key:
            TransactionAnalysis.objects.filter(session_key=session_key).delete()
        return JsonResponse({"deleted": True})
    records = TransactionAnalysis.objects.filter(session_key=session_key) if session_key else TransactionAnalysis.objects.none()
    summary = records.aggregate(total=Count("id"), flagged=Count("id", filter=Q(is_fraud=True)))
    return JsonResponse({
        "summary": {"total": summary["total"], "flagged": summary["flagged"], "clear": summary["total"] - summary["flagged"]},
        "transactions": [{
            "id": f"TX-{row.pk:06d}", "amount": float(row.amount), "fraud": row.is_fraud,
            "probability": row.probability, "type": row.transaction_type,
            "rule_flagged": row.rule_flagged, "reason": row.rule_reason,
            "created_at": timezone.localtime(row.created_at).isoformat(),
        } for row in records[:100]],
    })
