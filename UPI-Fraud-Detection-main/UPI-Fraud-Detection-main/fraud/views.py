import csv
import io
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

MAX_BATCH_FILE_BYTES = 1_000_000
MAX_BATCH_ROWS = 100
BATCH_REQUIRED_FIELDS = (
    "type", "amount", "oldbalanceOrg", "newbalanceOrig",
    "oldbalanceDest", "newbalanceDest",
)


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


@require_POST
def batch_predict(request):
    if request.content_type != "multipart/form-data":
        return JsonResponse({"error": "Upload a CSV file as multipart form data."}, status=415)
    uploaded_file = request.FILES.get("file")
    if uploaded_file is None:
        return JsonResponse({"error": "Choose a CSV file to analyze."}, status=400)
    if not uploaded_file.name.lower().endswith(".csv"):
        return JsonResponse({"error": "The uploaded file must have a .csv extension."}, status=415)
    if uploaded_file.size > MAX_BATCH_FILE_BYTES:
        return JsonResponse({"error": "CSV files must be 1 MB or smaller."}, status=413)

    try:
        content = uploaded_file.read().decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(content, newline=""), strict=True)
        if not reader.fieldnames:
            return JsonResponse({"error": "The CSV must include a header row."}, status=400)
        headers = [header.strip() if header else "" for header in reader.fieldnames]
        if len(headers) != len(set(headers)):
            return JsonResponse({"error": "The CSV contains duplicate column names."}, status=400)
        reader.fieldnames = headers
        missing = [field for field in BATCH_REQUIRED_FIELDS if field not in headers]
        if missing:
            return JsonResponse({
                "error": "Missing required CSV columns: " + ", ".join(missing) + ".",
            }, status=400)

        rows = []
        for row_number, row in enumerate(reader, start=2):
            if not any(value and value.strip() for value in row.values() if isinstance(value, str)):
                continue
            if len(rows) >= MAX_BATCH_ROWS:
                return JsonResponse({"error": f"CSV files can contain at most {MAX_BATCH_ROWS} transactions."}, status=400)
            if None in row:
                rows.append((row_number, None, "This row has more values than the header."))
                continue

            payload = {field: (row.get(field) or "").strip() for field in BATCH_REQUIRED_FIELDS}
            row_error = ""
            for field in ("hour", "step"):
                value = (row.get(field) or "").strip()
                if value:
                    try:
                        payload[field] = float(value)
                    except ValueError:
                        row_error = f"{field} must be a whole number."
                        break
            rows.append((row_number, payload, row_error))

        if not rows:
            return JsonResponse({"error": "The CSV does not contain any transaction rows."}, status=400)
    except (UnicodeDecodeError, csv.Error):
        return JsonResponse({"error": "Could not read the CSV. Check its encoding and formatting."}, status=400)

    results = []
    records = []
    try:
        for row_number, payload, row_error in rows:
            if row_error:
                results.append({"row": row_number, "error": row_error})
                continue
            try:
                result = analyze(payload)
            except ValueError as exc:
                results.append({"row": row_number, "error": str(exc)})
                continue

            features = result["features"]
            records.append(TransactionAnalysis(
                transaction_type=features["tx_type"],
                amount=Decimal(str(features["amount"])).quantize(Decimal("0.01")),
                is_fraud=bool(result["is_fraud"]),
                probability=result["probability"],
                rule_flagged=result["rule_flagged"],
                rule_reason=result["rule_reason"],
            ))
            results.append({
                "row": row_number,
                "type": features["tx_type"],
                "amount": features["amount"],
                "is_fraud": result["is_fraud"],
                "probability": result["probability"],
                "rule_flagged": result["rule_flagged"],
                "rule_reason": result["rule_reason"],
            })

        if records:
            if request.session.session_key is None:
                request.session.create()
            for record in records:
                record.session_key = request.session.session_key
            TransactionAnalysis.objects.bulk_create(records)
    except RuntimeError:
        logger.exception("RupeeShield batch model inference failed")
        return JsonResponse({"error": "The prediction model is unavailable."}, status=503)
    except Exception:
        logger.exception("RupeeShield batch prediction failed")
        return JsonResponse({"error": "Batch analysis could not be completed."}, status=500)

    return JsonResponse({
        "total": len(rows),
        "analyzed": len(records),
        "failed": len(rows) - len(records),
        "results": results,
    })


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
