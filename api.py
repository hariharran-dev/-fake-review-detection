import json
import os
import csv
import io

from flask import Flask, request, send_file
from src.report import create_pdf

from src.predict import predict, predict_many
from src.preprocess import clean, ROOT
from src.history import history, save
from src.explain import explain

app = Flask(__name__)
app.config["HISTORY_ENABLED"] = os.getenv("HISTORY_ENABLED", "1") == "1"
comparison_path = ROOT / "reports/comparison.json"
comparison = json.loads(comparison_path.read_text()) if comparison_path.exists() else None


@app.before_request
def limits():
    if request.endpoint == "report":
        request.max_content_length = 12_100_000
    if not app.config["HISTORY_ENABLED"] and (
        request.endpoint == "history" or request.headers.get("X-Save-History") == "yes"
    ):
        return {"error": "History disabled on this server."}, 403


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/report")
def report():
    texts = request.get_json(silent=True)
    if not isinstance(texts, list) or not 1 <= len(texts) <= 1000:
        return {"error": "Provide 1 to 1,000 reviews."}, 400
    try:
        for text in texts:
            clean(text)
        if sum(len(t.encode("utf8")) for t in texts) > 2_000_000:
            return too_large(None)
    except ValueError:
        return {"error": "Invalid review text."}, 400
    if not comparison:
        return {"error": "Run python -m src.compare first."}, 503
    return send_file(create_pdf(texts, comparison), mimetype="application/pdf",
                     as_attachment=True, download_name="review-analysis.pdf")



app.config["HISTORY_DB"] = ROOT / "data/history.sqlite3"
app.add_url_rule("/history", view_func=history, methods=["GET", "DELETE"])
app.config["MAX_CONTENT_LENGTH"] = 2200000


@app.errorhandler(413)
def too_large(_):
    return {"error": "Choose a CSV under 2 MB."}, 413


@app.post("/explain")
@app.post("/predict")
def classify():
    data = request.get_json(silent=True)
    try:
        text = data.get("text") if isinstance(data, dict) else None
        if request.path == "/explain":
            return explain(text)
        result = predict(text)
        save([dict(result, text=text)], "Single")
        return result
    except ValueError as error:
        return {"error": str(error)}, 400


@app.post("/batch")
def batch():
    upload = request.files.get("file")
    if not upload:
        return {"error": "Select a CSV file."}, 400
    raw = upload.read()
    if len(raw) > 2000000:
        return too_large(None)
    texts = []
    try:
        reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        header = [v.strip().lower() for v in next(reader, [])]
        if header.count("text") != 1:
            return {"error": "Include one column named text."}, 400
        index = header.index("text")
        for number, row in enumerate(reader, 2):
            if not row:
                continue
            if len(texts) >= 1000:
                return {"error": "Upload at most 1,000 reviews."}, 400
            if len(row) != len(header):
                return {"error": f"Check the column count in record {number}."}, 400
            try:
                clean(row[index])
            except ValueError as error:
                return {"error": f"Record {number}: {error}"}, 400
            texts.append(row[index])
    except (UnicodeError, csv.Error):
        return {"error": "Check CSV quoting and save as UTF-8."}, 400
    if not texts:
        return {"error": "Add at least one review."}, 400
    results = predict_many(texts)
    rows = [dict(result, text=text) for text, result in zip(texts, results)]
    save(rows, "CSV")
    return {"rows": rows}


if __name__ == "__main__":
    app.run(port=5001)
