import unittest

from app import app
from src.predict import predict


class PredictionTests(unittest.TestCase):
    def test_examples(self):
        from src.preprocess import ROOT, dataset
        if not all((ROOT / "data/processed" / f).exists() for f in ("reviews.csv", "test.csv")):
            self.skipTest("Run python -m src.prepare to enable the dataset check")
        train, _ = dataset("reviews.csv")
        test, labels = dataset("test.csv")
        self.assertTrue(set(map(str.casefold, train)).isdisjoint(map(str.casefold, test)))
        sample = list(zip(test, labels))[:100]
        self.assertGreater(sum(predict(t)["label"] == y for t,y in sample), 80)

    def test_unknown(self):
        self.assertIsNone(predict("xyzzy")["fake_score"])

    def test_api(self):
        client = app.test_client()
        self.assertEqual(client.get("/").status_code, 200)
        for value in [" ", 1, None, "x" * 10001]:
            self.assertEqual(client.post("/predict", json={"text": value}).status_code, 400)
        data = {"text": "Amazing deal"}
        self.assertEqual(client.post("/predict", json=data).json, predict(data["text"]))
