import json

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from sklearn.metrics import classification_report, ConfusionMatrixDisplay

from .predict import predict
from .preprocess import ROOT, dataset


if __name__ == "__main__":
    texts, labels = dataset("test.csv")
    guesses = [predict(t)["label"] for t in texts]
    report = classification_report(labels, guesses, output_dict=True, zero_division=0)
    out = ROOT / "reports"
    out.mkdir(exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(report, indent=2))
    chart = ConfusionMatrixDisplay.from_predictions(labels, guesses, cmap="Blues")
    chart.ax_.set_title("Salminen et al. (fake = generated, real = original)")
    plt.savefig(out / "confusion_matrix.png", bbox_inches="tight")
