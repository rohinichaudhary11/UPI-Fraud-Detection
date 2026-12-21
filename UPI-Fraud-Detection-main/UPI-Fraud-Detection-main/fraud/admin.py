from django.contrib import admin

from .models import TransactionAnalysis


@admin.register(TransactionAnalysis)
class TransactionAnalysisAdmin(admin.ModelAdmin):
    list_display = ("created_at", "transaction_type", "amount", "is_fraud", "probability", "rule_flagged")
    list_filter = ("is_fraud", "rule_flagged", "transaction_type", "created_at")
    search_fields = ("rule_reason",)
    readonly_fields = ("session_key", "transaction_type", "amount", "is_fraud", "probability", "rule_flagged", "rule_reason", "created_at")
    ordering = ("-created_at",)
