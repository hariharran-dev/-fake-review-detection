# Operations and API guide

Run commands from the repository root.

Run `run_app.bat` on Windows with Python 3.12 installed. Open http://127.0.0.1:5050. Press Ctrl+C to stop the local Waitress server.

POST JSON such as `{"text":"The handle broke after two weeks"}` to `/predict`. The response includes label and fake_score (0 to 1). Unseen vocabulary returns unknown and null. Input is limited to 10,000 characters.

The API retains fake for computer-generated (CG) and real for original (OR). The score measures similarity to generated text and is uncalibrated. Neither class establishes purchase history or fraud.

## Data and evaluation

Salminen et al., Creating and detecting fake reviews of online products, [dataset](https://osf.io/tyue9/). Download the [CSV mirror](https://raw.githubusercontent.com/SayamAlt/Fake-Reviews-Detection/main/fake%20reviews%20dataset.csv) as data/raw/salminen.csv if missing.

Whitespace normalization and case-insensitive deduplication with conflicting labels discarded left 40,405 reviews. A stratified random split (seed 42) yielded 32,324 training and 8,081 test examples. TF-IDF unigram and bigram logistic regression achieved 94.88% accuracy on this split. Similar products or phrasing may occur across splits. Performance on other generators and real-world manipulation is unknown.

Stop the server before retraining. Run these commands in PowerShell after installing requirements into .venv.

```
.\.venv\Scripts\python -m src.prepare
.\.venv\Scripts\python -m src.train
.\.venv\Scripts\python -m src.evaluate
.\.venv\Scripts\python -m src.compare
.\.venv\Scripts\python -m unittest discover -s tests
```

See reports/metrics.json and reports/confusion_matrix.png. Only load trusted joblib files.


## Dashboard

Select Bulk CSV and download the sample file, or upload a UTF-8 CSV with one column named text. Additional columns are ignored. Limits are 1,000 reviews, 2 MB and 10,000 characters per review. POST the same file as multipart field file to /batch for JSON results.

The ring shows the generated score for a single review or class counts for a batch. Histogram bins include their lower boundary, with 100% included in the last bin. Unscored reviews have no matching vocabulary and are excluded from the histogram.

Download CSV or JSON before editing the input or switching modes. Both reports include review text, predicted class and a generated score from 0 to 1. CSV prefixes potential spreadsheet formulas with an apostrophe. JSON preserves input text.

## Explanations and saved reviews

Use Explain beside a batch or saved result to inspect up to six terms ranked by absolute TF-IDF value times logistic regression coefficient, oriented toward generated text. The intercept and remaining features also affect the score. Highlights are associations learned from training data.

Saving is opt-in. The checkbox preference and theme persist in the browser. The local server stores selected inputs in plain text in data/history.sqlite3 until Clear history deletes all saved records. All users of this server share that database. Keep the server private. Exports and current analysis results are separate from history.

POST /explain with the same JSON as /predict. Add X-Save-History: yes to /predict or /batch to save results. GET /history?page=1 returns ten rows and overall counts. DELETE /history clears the database.

## Model comparison and PDF export

Run src.compare after training and restart the service to load reports/comparison.json. The benchmark reuses the trained logistic regression pipeline and its TF-IDF vocabulary. It fits LinearSVC and MultinomialNB on the same training features and evaluates all three on the same test split. Generated text is the positive class. The SVM scored 95.15% accuracy, logistic regression 94.88%, and Naive Bayes 90.11%. The app keeps logistic regression for its score and signed log-odds explanations. Repeated comparisons on this split do not establish a statistically significant improvement.

Select PDF in Review results for a summary, benchmark table and scored excerpts. The server recomputes predictions from the submitted texts without saving history. POST /report accepts a JSON array of 1 to 1,000 review strings totaling at most 2 MB of UTF-8 text. PDF excerpts use up to 180 characters and replace unsupported characters with question marks. Use JSON to preserve full Unicode text.

## Container deployment

From the directory containing Dockerfile, run

~~~powershell
docker build -t review-check .
docker run --rm -p 127.0.0.1:8080:8080 review-check
~~~

Open http://127.0.0.1:8080 and check /health. The image includes the model and benchmark and excludes the dataset and SQLite database. The GitHub Actions workflow tests the container if this directory is the repository root.

For a managed container host, use the Dockerfile, keep the default command, and configure the HTTP health probe on /health. Waitress binds to HOST=0.0.0.0 inside the image and reads PORT (default 8080). Keep HISTORY_ENABLED=0 for shared deployments. Use private ingress or require access control, HTTPS and request limits at the hosting layer before exposing the app. Review text is sent to the server for processing. The app does not provide user accounts or tenant isolation.
