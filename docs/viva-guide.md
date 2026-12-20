# Review check — viva guide

## Scope and data

### 1. What is the aim of this project?

To measure how well wording separates generated and original product reviews, then show the predictions and their explanations in a usable web app.

### 2. What does the term fake mean in the API?

It maps to the CG label for computer-generated text. The real label maps to OR for original text. Neither label verifies a purchase or the truth of a claim.

### 3. Where did the reviews come from?

Salminen and colleagues used original Amazon reviews and GPT-2 generated examples. The source CSV contains 20,216 rows per class. The report links to the study and dataset.

### 4. Why did the dataset shrink by 27 rows?

I normalized whitespace and grouped case-insensitive copies. Each same-label group kept one example. Groups with conflicting labels were discarded. This left 40,405 usable reviews.

### 5. How did you divide the data?

A stratified split with seed 42 assigned 32,324 reviews to training and 8,081 to testing. Stratification keeps the class proportions similar in both sets.

### 6. How did you address data leakage?

I removed exact normalized duplicates before splitting and fitted the vocabulary on training data only. A test checks text overlap. Similar phrasing and products may still appear in both subsets.

## Features and decisions

### 7. Why use TF-IDF?

It emphasizes words that matter within a review while reducing the influence of terms common across the corpus. The resulting sparse vectors work well with linear classifiers.

### 8. Why include bigrams?

A pair such as “but it” can carry a different association from either word alone. The model uses individual tokens and adjacent pairs found in at least three training documents.

### 9. What is sublinear term frequency?

For a present term, the weight uses 1 + ln(count). Repeating a word ten times therefore gives it less than ten times the term-frequency weight of one occurrence.

### 10. Why keep logistic regression if SVM scored higher?

Linear SVM correctly classified 22 more examples on this split. Logistic regression already supports the current score and signed log-odds explanation. An SVM margin would need separate validation before use on the same scale.

### 11. How are the highlighted terms selected?

Multiply each TF-IDF value by its coefficient, orient the sign toward the generated class and rank by absolute contribution. Up to six terms appear. The intercept and remaining features still affect the result.

### 12. What happens when no terms match?

The service returns unknown with a null score. The dashboard marks that row unscored and omits it from score bins. Blank text fails validation before inference.

## Evaluation and limitations

### 13. How is accuracy calculated?

The active classifier got 3,798 generated and 3,869 original reviews right. Dividing 7,667 correct predictions by 8,081 test reviews gives 94.88% accuracy.

### 14. How do precision and recall differ?

Precision asks how many flagged reviews were generated: 3,798 / 3,972 = 95.62%. Recall asks how many generated reviews were flagged: 3,798 / 4,038 = 94.06%.

### 15. What is the F1 score?

F1 is twice precision times recall divided by their sum. The generated-class F1 is 94.83%. It balances precision and recall without directly counting true negatives.

### 16. Which errors did you observe?

The classifier flagged 174 original reviews and missed 240 generated reviews. A false alert could unfairly target an author. A missed example could pass through a review queue.

### 17. Would a higher threshold improve the model?

It generally reduces positive predictions and can lower recall. Precision may improve. I would choose a threshold on separate validation data using the relative costs of missed reviews and false alerts.

### 18. Can 95.62% precision be expected in production?

Prevalence matters. If 5% of 10,000 reviews were generated and error rates held, about 470 true alerts and 409 false alerts would give roughly 53% precision. This is a hypothetical example.

## Implementation and demonstration

### 19. How does a request flow through the app?

Waitress serves Flask. A route validates text, then the cached pipeline transforms and scores it. The browser displays the result. The explanation endpoint calculates term contributions separately.

### 20. What protects saved review text?

Saving is optional. Local SQLite stores plain text and everyone with server access shares the same history. The container disables history by default. A shared deployment needs user isolation and access controls.

### 21. What are the batch limits?

Use a UTF-8 CSV with one text column, at most 1,000 reviews and 2 MB. Each review may contain up to 10,000 characters. Additional columns are ignored.

### 22. What has been tested?

All ten tests passed with the dataset available. A clean checkout skips one dataset-dependent check. Edge verified the demo and PDF export. The Docker image still needs testing on a Docker host.

### 23. How would you demonstrate the system?

Run run_app.bat and open localhost:5050. Choose Try example, analyze and explain the 54.5% score. Switch to Bulk CSV, upload static/sample.csv and export the PDF. The five rows have no verified labels.

### 24. What would you improve next?

Reserve new reviews from unseen products and more recent generators. Measure errors across categories, check calibration and evaluate thresholds on held-out validation data before a final independent test.
