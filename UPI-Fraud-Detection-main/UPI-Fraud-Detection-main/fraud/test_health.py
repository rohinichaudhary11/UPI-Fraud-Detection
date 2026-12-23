from unittest.mock import patch

from django.test import SimpleTestCase


class HealthEndpointTests(SimpleTestCase):
    @patch("fraud.views.get_model")
    def test_health_reports_loaded_model(self, get_model):
        get_model.return_value.predict = lambda values: [0]

        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "model_loaded": True})

    @patch("fraud.views.get_model", side_effect=RuntimeError("missing"))
    def test_health_reports_unavailable_model(self, get_model):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 503)
        self.assertFalse(response.json()["model_loaded"])
