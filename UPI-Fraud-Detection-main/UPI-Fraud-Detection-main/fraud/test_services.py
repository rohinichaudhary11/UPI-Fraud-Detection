from django.test import SimpleTestCase

from .services import compute_features_and_values


class FeatureValidationTests(SimpleTestCase):
    def valid_payload(self):
        return {
            "type": "TRANSFER", "amount": 100, "oldbalanceOrg": 500,
            "newbalanceOrig": 400, "oldbalanceDest": 200,
            "newbalanceDest": 300, "hour": 9,
        }

    def test_features_include_transfer_and_night_flags(self):
        frame, values = compute_features_and_values(self.valid_payload())

        self.assertEqual(values["type_TRANSFER"], 1)
        self.assertEqual(values["is_night"], 0)
        self.assertEqual(list(frame.columns)[0], "amount")

    def test_step_and_hour_cannot_be_combined(self):
        payload = self.valid_payload()
        payload["step"] = 12

        with self.assertRaisesMessage(ValueError, "either hour or step"):
            compute_features_and_values(payload)
