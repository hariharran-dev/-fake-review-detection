import io
import tempfile
import unittest
from pathlib import Path

from app import app
from src.predict import load_model


class InsightsTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(app.config.update, HISTORY_DB=app.config["HISTORY_DB"])
        app.config["HISTORY_DB"] = Path(folder.name) / "test.sqlite3"
        self.client = app.test_client()

    def test_history(self):
        headers = {"X-Save-History": "yes"}
        self.client.post("/predict", json={"text": "private"})
        self.assertEqual(self.client.get("/history").json["rows"], [])
        self.client.post("/predict", json={"text": "xyzzy"}, headers=headers)
        self.client.post("/batch", headers=headers, data={
            "file": (io.BytesIO(b"text\n" + b"Nice product\n"*10), "test.csv")})
        page = self.client.get("/history?page=2").json
        self.assertEqual(sum(page["counts"].values()), 11)
        self.assertEqual(page["rows"][0]["text"], "xyzzy")
        self.assertEqual(page["counts"]["unknown"], 1)
        self.client.delete("/history")
        self.assertEqual(self.client.get("/history").json["rows"], [])

    def test_weights(self):
        text = "Amazing product"
        result = self.client.post("/explain", json={"text": text}).json
        self.assertEqual("".join(piece for piece, _ in result["spans"]), text)
        model = load_model()
        total = sum(t["weight"] for t in result["terms"])
        self.assertAlmostEqual(total - model[-1].intercept_[0], -model.decision_function([text])[0])
        self.assertEqual(self.client.post("/explain", json={"text": "xyzzy"}).json["terms"], [])
