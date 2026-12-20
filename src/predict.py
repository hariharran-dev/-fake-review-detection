from functools import cache

import joblib

from .preprocess import MODEL, clean


@cache
def load_model():
    return joblib.load(MODEL)


def predict_many(texts):
    model = load_model()
    features = model[0].transform([clean(text) for text in texts])
    scores = model[-1].predict_proba(features)[:, list(model.classes_).index("fake")]
    return [
        {"label": "fake" if score >= .5 else "real", "fake_score": round(float(score), 4)}
        if count else {"label": "unknown", "fake_score": None}
        for score, count in zip(scores, features.getnnz(axis=1))
    ]


def predict(text):
    return predict_many([text])[0]
