from django.db import models


class TransactionAnalysis(models.Model):
    """A privacy-scoped analysis attached to one browser session."""

    session_key = models.CharField(max_length=40, db_index=True)
    transaction_type = models.CharField(max_length=8)
    amount = models.DecimalField(max_digits=16, decimal_places=2)
    is_fraud = models.BooleanField()
    probability = models.FloatField()
    rule_flagged = models.BooleanField(default=False)
    rule_reason = models.CharField(max_length=160, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "transaction analyses"

    def __str__(self):
        return f"{self.transaction_type} ₹{self.amount} — {'flagged' if self.is_fraud else 'clear'}"
