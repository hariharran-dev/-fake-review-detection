import json

from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

from .preprocess import ROOT, dataset
from .predict import load_model


def compare():
    texts, labels = dataset("reviews.csv")
    held_out, truth = dataset("test.csv")
    if not set(map(str.casefold, texts)).isdisjoint(map(str.casefold, held_out)):
        raise ValueError("Training and test reviews overlap")
    model = load_model()
    train = model[0].transform(texts)
    test = model[0].transform(held_out)
    estimators = {
        "Logistic regression": model[-1],
        "Linear SVM": LinearSVC(C=1, dual="auto", random_state=42).fit(train, labels),
        "Multinomial Naive Bayes": MultinomialNB(alpha=1).fit(train, labels),
    }
    scores = {}
    for name, estimator in estimators.items():
        predictions = estimator.predict(test)
        precision, recall, f1, _ = precision_recall_fscore_support(
            truth, predictions, average="binary", pos_label="fake")
        scores[name] = dict(accuracy=accuracy_score(truth, predictions),
                            precision=precision, recall=recall, f1=f1)
    report = dict(training=len(labels), testing=len(truth), scores=scores)
    path = ROOT / "reports/comparison.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf8")
    print(path.read_text())


if __name__ == "__main__":
    compare()
