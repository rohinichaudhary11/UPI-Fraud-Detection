import unittest

import app as application


class FakeModel:
    classes_ = [0, 1]

    def predict(self, frame):
        return [1]

    def predict_proba(self, frame):
        return [[0.2, 0.8]]


class PredictionApiTests(unittest.TestCase):
    def setUp(self):
        application.app.config["TESTING"] = True
        self.client = application.app.test_client()
        self.original_pipe = application.pipe
        application.pipe = FakeModel()

    def tearDown(self):
        application.pipe = self.original_pipe

    def payload(self):
        return {"type": "TRANSFER", "amount": 100, "oldbalanceOrg": 500,
                "newbalanceOrig": 400, "oldbalanceDest": 200, "newbalanceDest": 300,
                "hour": 12}

    def test_prediction_uses_fraud_class_probability_and_threshold(self):
        response = self.client.post("/predict", json=self.payload())
        self.assertEqual(response.status_code, 200)
        body = response.get_json()
        self.assertEqual(body["is_fraud"], 1)
        self.assertEqual(body["probability"], 0.8)
        self.assertIn("threshold", body)
        self.assertEqual(body["features"]["hour"], 12)

    def test_rejects_non_json_and_invalid_values(self):
        self.assertEqual(self.client.post("/predict", data="{}").status_code, 415)
        payload = self.payload()
        payload["amount"] = float("inf")
        self.assertEqual(self.client.post("/predict", json=payload).status_code, 400)

    def test_rejects_conflicting_time_fields(self):
        payload = self.payload()
        payload["step"] = 3
        self.assertEqual(self.client.post("/predict", json=payload).status_code, 400)

    def test_health_and_metrics_are_available(self):
        self.assertEqual(self.client.get("/health").status_code, 200)
        self.assertEqual(self.client.get("/metrics").status_code, 200)


if __name__ == "__main__":
    unittest.main()
