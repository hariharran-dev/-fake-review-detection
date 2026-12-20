# Review check

A local web app for comparing the wording of English product reviews with computer-generated and original Amazon reviews. Analyze a single review or a CSV, explore the words that influenced a prediction, and download the results.

**[Project report (PDF)](docs/project-report.pdf)** · [Architecture](docs/architecture.svg) · [Setup, API and deployment](docs/operations.md) · [Sample CSV](static/sample.csv)

![Review check dashboard showing a sample review with a generated text score of 54.5%](docs/dashboard.png)

The classifier estimates similarity to the training examples. It cannot verify a purchase, identify a reviewer or establish fraud. A score near 50% is close to the decision boundary.

## Academic materials

- [Seven-page report with fillable cover](docs/submission-report.pdf) and [six-page report body](docs/project-report.pdf)
- [Editable PowerPoint with speaker notes](docs/presentation.pptx) and [slide PDF](docs/presentation.pdf)
- [24 viva questions and answers](docs/viva-guide.pdf) and [editable guide](docs/viva-guide.md)
- Standalone cover in [Word](docs/cover.docx) or [fillable PDF](docs/cover.pdf)

Save a separate copy of the completed report to keep personal details out of version control. The presentation has blank presenter and department fields on the title slide.

## Run locally

Use Python 3.12 and a trusted copy of the repository. The fitted Joblib pipeline is included. Loading an untrusted Joblib file can execute code.

**Windows** — double-click `run_app.bat`. The launcher creates a virtual environment and installs dependencies on first use.

**Linux or macOS**

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python serve.py
```

Open [localhost:5050](http://127.0.0.1:5050). Use **Try example → Analyze review**, then inspect the highlighted words. For multiple reviews, choose **Bulk CSV**, select the [sample](static/sample.csv) and run the analysis. The CSV needs a `text` column and UTF-8 encoding. Limits are 1,000 rows, 2 MB per file and 10,000 characters per review.

- **Explain** shows up to six words or phrases and how they shift the generated score.
- **PDF** summarizes the results. **CSV** and **JSON** include the full review text.
- **History** is optional. The local SQLite database stores saved text in plain text and is shared across users of the same server. **Clear history** removes all saved rows. The container disables history by default.

## Evaluation

The [Salminen et al. dataset](https://osf.io/tyue9/) yielded 40,405 distinct usable reviews after cleaning. The models used the same TF-IDF features and the same 32,324 training and 8,081 test rows. Precision, recall and F1 refer to the generated class.

| Classifier | Accuracy | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: |
| Logistic regression (active) | 94.88% | 95.62% | 94.06% | 94.83% |
| Linear SVM | 95.15% | 95.78% | 94.45% | 95.11% |
| Multinomial Naive Bayes | 90.11% | 86.30% | 95.34% | 90.60% |

The SVM had the highest observed accuracy. Logistic regression supplies the dashboard score and signed feature contributions. On the test split it flagged 174 of 4,043 original reviews as generated. Performance on newer generators and other marketplaces remains unmeasured.

[Benchmark JSON](reports/comparison.json) · [Per-class metrics](reports/metrics.json) · [Confusion matrix](reports/confusion_matrix.png) · [Research paper](https://www.sciencedirect.com/science/article/pii/S0969698921003374)

## Architecture

![Offline model training and the browser, Flask inference service, history and reporting components](docs/architecture.svg)

| Location | Responsibility |
| --- | --- |
| `src/prepare.py`, `train.py`, `evaluate.py`, `compare.py` | Prepare data, train and benchmark the classifiers |
| `src/predict.py`, `explain.py`, `history.py`, `report.py` | Score reviews, explain terms, store history and build PDFs |
| `app.py`, `api.py`, `serve.py` | Flask views, HTTP routes and Waitress startup |
| `templates/`, `static/` | Browser interface, charts, exports and sample data |
| `tests/`, `.github/workflows/` | Python tests and container smoke test |

## Verify or reproduce

Run `python -m unittest discover -s tests -v` with the project environment active. The dataset check skips when the training and test CSVs are absent. Follow the [reproduction instructions](docs/operations.md#data-and-evaluation) for all ten tests and retraining. The dataset and saved user history are excluded from Git.

The [container instructions](docs/operations.md#container-deployment) describe the Docker build, port and health endpoint. Keep the app private unless the hosting layer provides authentication and request limits.
