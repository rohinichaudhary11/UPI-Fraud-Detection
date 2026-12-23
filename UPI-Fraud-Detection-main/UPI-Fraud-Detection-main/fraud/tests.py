from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from .models import TransactionAnalysis
from .views import MAX_BATCH_ROWS


class BatchPredictionTests(TestCase):
    headers = "type,amount,oldbalanceOrg,newbalanceOrig,oldbalanceDest,newbalanceDest,hour\n"

    @staticmethod
    def fake_analyze(payload):
        amount = float(payload["amount"])
        if amount <= 0:
            raise ValueError("Transaction amount must be greater than zero.")
        return {
            "is_fraud": 0,
            "probability": 0.02,
            "rule_flagged": False,
            "rule_reason": "",
            "features": {"tx_type": payload["type"].upper(), "amount": amount},
        }

    def upload(self, content, name="transactions.csv"):
        return self.client.post(
            "/api/batch-predict",
            {"file": SimpleUploadedFile(name, content.encode("utf-8"), content_type="text/csv")},
        )

    @patch("fraud.views.analyze")
    def test_batch_scores_valid_rows_and_reports_invalid_rows(self, analyze):
        analyze.side_effect = self.fake_analyze
        response = self.upload(
            self.headers
            + "TRANSFER,100,500,400,200,300,9\n"
            + "PAYMENT,0,500,500,200,200,10\n"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["analyzed"], 1)
        self.assertEqual(response.json()["failed"], 1)
        self.assertEqual(response.json()["results"][1]["row"], 3)
        self.assertIn("greater than zero", response.json()["results"][1]["error"])
        self.assertEqual(response.json()["results"][0]["amount"], 100)
        self.assertEqual(analyze.call_args_list[0].args[0]["hour"], 9.0)
        record = TransactionAnalysis.objects.get()
        self.assertEqual(record.session_key, self.client.session.session_key)
        self.assertEqual(record.transaction_type, "TRANSFER")

    def test_batch_requires_model_fields_in_csv_header(self):
        response = self.upload("type,amount\nTRANSFER,100\n")

        self.assertEqual(response.status_code, 400)
        self.assertIn("oldbalanceOrg", response.json()["error"])

    @patch("fraud.views.analyze")
    def test_batch_returns_model_probability_for_valid_transactions(self, analyze):
        analyze.side_effect = self.fake_analyze
        response = self.upload(
            self.headers + "TRANSFER,100,500,400,200,300,9\n"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["analyzed"], 1)
        self.assertGreaterEqual(response.json()["results"][0]["probability"], 0)
        self.assertLessEqual(response.json()["results"][0]["probability"], 1)

    @patch("fraud.views.analyze")
    def test_batch_rejects_more_than_row_limit_without_scoring(self, analyze):
        analyze.side_effect = self.fake_analyze
        csv_rows = self.headers + "".join(
            "TRANSFER,100,500,400,200,300,9\n" for _ in range(MAX_BATCH_ROWS + 1)
        )

        response = self.upload(csv_rows)

        self.assertEqual(response.status_code, 400)
        self.assertIn(str(MAX_BATCH_ROWS), response.json()["error"])
        analyze.assert_not_called()

    def test_batch_rejects_non_csv_upload(self):
        response = self.upload(self.headers, name="transactions.txt")

        self.assertEqual(response.status_code, 415)
