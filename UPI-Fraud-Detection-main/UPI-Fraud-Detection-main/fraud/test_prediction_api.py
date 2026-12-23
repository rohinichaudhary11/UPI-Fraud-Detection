from unittest.mock import patch

from django.test import TestCase


class PredictionApiTests(TestCase):
    def test_predict_requires_json_content_type(self):
        response = self.client.post("/predict", data="{}", content_type="text/plain")

        self.assertEqual(response.status_code, 415)
        self.assertIn("Content-Type", response.json()["error"])

    def test_predict_rejects_malformed_json(self):
        response = self.client.post("/predict", data="{", content_type="application/json")

        self.assertEqual(response.status_code, 400)

    @patch("fraud.views.analyze", side_effect=ValueError("bad transaction"))
    def test_predict_returns_validation_error(self, analyze):
        response = self.client.post("/predict", data="{}", content_type="application/json")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"error": "bad transaction"})
