import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "models/fake_review_model.joblib"


def clean(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Enter a review.")
    if len(text) > 10000:
        raise ValueError("Use at most 10,000 characters.")
    return " ".join(text.split())


def dataset(name):
    with (ROOT / "data/processed" / name).open(encoding="utf-8-sig", newline="") as f:
        rows = [(clean(r["text"]), r["label"]) for r in csv.DictReader(f)]
    if {label for _, label in rows} != {"fake", "real"}:
        raise ValueError("Expected both fake and real labels")
    return tuple(zip(*rows))
