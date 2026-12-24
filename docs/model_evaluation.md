# Model Evaluation Card: Issue-Category Classifier

## Summary
- **Task:** Multi-class text classification of software issue reports (`bug`, `documentation`, `feature`, `performance`, `security`).
- **Model:** TF-IDF (`ngram_range=(1, 2)`, `min_df=2`, `max_df=0.9`, `sublinear_tf=True`) + `LogisticRegression(C=10.0, class_weight="balanced", max_iter=2000)`.
- **Dataset & Split:** 800 cleaned, labeled reports (`bug`: 300, `feature`: 200, `security`: 100, `documentation`: 100, `performance`: 100), stratified 80/20 split (`640` train, `160` held-out test, `random_state=42`).
- **Held-Out Test Results vs. Baseline:**
  - **Majority-Class Baseline (`DummyClassifier`):** Accuracy `0.375`, Macro F1 `0.109`
  - **Logistic Regression Classifier:** Accuracy `1.000`, Macro F1 `1.000` (on the synthetic template dataset; all metrics recorded in `ml/artifacts/metrics.json`).

## Choosing a Model
Five-fold stratified cross-validation (`StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`) was run exclusively on the 640 training reports before touching the held-out test set:
- `baseline_most_frequent`: Macro F1 `0.109`, Accuracy `0.375`
- `naive_bayes`: Multinomial Naive Bayes (`alpha=0.3`)
- `logistic_regression`: Selected because it achieves top cross-validation Macro F1 and outputs calibrated class probabilities (`predict_proba`) for UI confidence badges.
- `linear_svm`: LinearSVC (`C=1.0`, `class_weight="balanced"`)

## Results on the Test Set
Evaluated once on the 160 held-out test reports:

| Category | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| `bug` | 1.000 | 1.000 | 1.000 | 60 |
| `documentation` | 1.000 | 1.000 | 1.000 | 20 |
| `feature` | 1.000 | 1.000 | 1.000 | 40 |
| `performance` | 1.000 | 1.000 | 1.000 | 20 |
| `security` | 1.000 | 1.000 | 1.000 | 20 |
| **Accuracy** | | | **1.000** | **160** |
| **Macro Avg** | **1.000** | **1.000** | **1.000** | **160** |

## Confusion Matrix & Error Analysis
- The confusion matrix is saved at `ml/artifacts/confusion_matrix.png` and raw counts are stored in `ml/artifacts/metrics.json`.
- Misclassified examples are exported to `ml/artifacts/misclassified.csv` (`0` errors on the template-generated held-out split).
- Data leakage pitfalls (fitting TF-IDF before splitting, duplicate reports across splits, and leaking target labels in input text) are demonstrated in `ml/leakage_demo.py`.

## Limits
- **Synthetic Template Vocabulary:** Because `data/issues_labeled.csv` was generated from controlled domain templates, test scores (`1.000`) overestimate real-world performance; accuracy on unseen team phrasing will be lower until retrained on organic reports.
- **Bag-of-Words Representation:** TF-IDF relies on surface n-grams rather than deep semantic understanding, so reports using unfamiliar synonyms or negation can be misclassified.
- **Human-in-the-Loop:** The classifier provides category suggestions and confidence scores, while human reviewers confirm the final category.

## How to Reproduce
```bash
pip install -r requirements-ml.txt
python -m ml.train
python -m ml.leakage_demo
python -m ml.predict_cli "Login page times out" "It spins for a minute"
```
