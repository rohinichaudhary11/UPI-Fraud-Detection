from django.test import TestCase

from .models import TransactionAnalysis


class TransactionHistoryTests(TestCase):
    def test_history_is_scoped_to_the_current_session(self):
        self.client.get("/health")
        session_key = self.client.session.session_key
        TransactionAnalysis.objects.create(
            session_key=session_key, transaction_type="PAYMENT", amount="20.00",
            is_fraud=False, probability=0.1,
        )
        TransactionAnalysis.objects.create(
            session_key="other-session", transaction_type="TRANSFER", amount="99.00",
            is_fraud=True, probability=1.0,
        )

        response = self.client.get("/api/transactions")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["summary"], {"total": 1, "flagged": 0, "clear": 1})

    def test_delete_history_is_idempotent(self):
        response = self.client.delete("/api/transactions")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"deleted": True})
