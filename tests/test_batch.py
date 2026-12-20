import io
import unittest

from app import app
from src.predict import predict


class BatchTests(unittest.TestCase):
    def upload(self, data):
        response = app.test_client().post("/batch", data={"file": (io.BytesIO(data), "reviews.csv")})
        self.addCleanup(response.request.environ["wsgi.input"].close)
        self.addCleanup(response.close)
        return response

    def test_valid(self):
        result = self.upload(b'\xef\xbb\xbftext,id\n"Great, but short",1\nxyzzy,2')
        rows = result.get_json()["rows"]
        self.assertEqual(rows[0], dict(predict("Great, but short"), text="Great, but short"))
        self.assertEqual(rows[1]["label"], "unknown")

    def test_invalid(self):
        for data in (b"wrong\na", b"text\n", b"text\n  ", b"text\n\xff",
                     b'text\n"open', b"text\na,b", b"text\n" + b"a\n"*1001):
            with self.subTest(data=data[:20]):
                self.assertEqual(self.upload(data).status_code, 400)
        self.assertEqual(self.upload(b"x"*2000001).status_code, 413)
