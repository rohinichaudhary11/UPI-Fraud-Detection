import unittest

import pandas as pd

from train_model import FEATURES, make_features, metrics


class TrainingTests(unittest.TestCase):
    def test_features_match_inference_schema_and_exclude_identifiers(self):
        data = pd.DataFrame({"step": [25, 4], "type": ["TRANSFER", "CASH_OUT"],
            "amount": [100.0, 50.0], "oldbalanceOrg": [200.0, 50.0],
            "newbalanceOrig": [100.0, 0.0], "oldbalanceDest": [0.0, 10.0],
            "newbalanceDest": [100.0, 60.0], "nameOrig": ["a", "b"],
            "nameDest": ["c", "d"], "isFlaggedFraud": [0, 0]})
        result = make_features(data)
        self.assertEqual(list(result.columns), FEATURES)
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["hour"], 1)
        self.assertNotIn("nameOrig", result.columns)

    def test_metrics_report_classification_and_ranking_scores(self):
        result = metrics([0, 0, 1, 1], [0.1, 0.7, 0.8, 0.9], 0.75)
        self.assertEqual(result["confusion_matrix"], [[2, 0], [0, 2]])
        self.assertEqual(result["recall"], 1.0)
        self.assertIn("roc_auc", result)
        self.assertIn("f1", result)


if __name__ == "__main__":
    unittest.main()
