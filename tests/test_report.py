import io
import unittest
from unittest.mock import patch

from pypdf import PdfReader

from app import app


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_pdf(self):
        reviews = ["Great buy"] * 30 + ["xyzzy"]
        response = self.client.post("/report", json=reviews)
        self.assertEqual(response.mimetype, "application/pdf")
        pages = PdfReader(io.BytesIO(response.data)).pages
        self.assertGreater(len(pages), 1)
        self.assertIn("Linear SVM", pages[0].extract_text())
        self.assertIn("31. Unscored", pages[-1].extract_text())

    def test_limits(self):
        for reviews in ([], [" "], [None], ["test"] * 1001):
            self.assertEqual(self.client.post("/report", json=reviews).status_code, 400)
        self.assertEqual(self.client.post("/report", json=["a"*10000]*201).status_code, 413)

    def test_cloud(self):
        with patch.dict(app.config, HISTORY_ENABLED=False):
            self.assertEqual(self.client.get("/health").json, {"status": "ok"})
            self.assertIn(b'id="history" hidden', self.client.get("/").data)
            self.assertEqual(self.client.get("/history").status_code, 403)
            self.assertEqual(self.client.delete("/history").status_code, 403)
            denied = self.client.post("/predict", json={"text":"test"}, headers={"X-Save-History":"yes"})
            self.assertEqual(denied.status_code, 403)
