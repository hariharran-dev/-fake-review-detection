import csv
from sklearn.model_selection import train_test_split
from .preprocess import ROOT, clean


def prepare():
    unique = {}
    with (ROOT / "data/raw/salminen.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            text = clean(row["text_"])
            label = {"CG": "fake", "OR": "real"}[row["label"]]
            key = text.casefold()
            if key not in unique:
                unique[key] = (text, label)
            elif unique[key] and unique[key][1] != label:
                unique[key] = None
    rows = [pair for pair in unique.values() if pair]
    parts = train_test_split(rows, test_size=.2, random_state=42, stratify=[r[1] for r in rows])
    out = ROOT / "data/processed"
    out.mkdir(exist_ok=True)
    for name, part in zip(["reviews.csv", "test.csv"], parts):
        print(name, len(part))
        with (out / name).open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["text", "label"])
            writer.writerows(part)


if __name__ == "__main__":
    prepare()
