"""Train, compare, evaluate on held-out test set, and save artifacts."""

import json
from pathlib import Path
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import sklearn
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from ml.dataset import load_dataset
from ml.pipelines import candidate_pipelines

ARTIFACTS = Path("ml/artifacts")
RANDOM_STATE = 42
TEST_SIZE = 0.20
DEPLOYED_MODEL = "logistic_regression"


def compare_with_cross_validation(train_text, train_labels) -> dict[str, dict[str, float]]:
    """Compare candidates on training data only using 5-fold StratifiedKFold."""
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    results = {}
    print(f"{'candidate':<25} {'macro F1':>9} {'std':>7} {'accuracy':>9}")
    for name, pipeline in candidate_pipelines().items():
        f1_scores = cross_val_score(pipeline, train_text, train_labels, cv=folds, scoring="f1_macro")
        acc_scores = cross_val_score(pipeline, train_text, train_labels, cv=folds, scoring="accuracy")
        results[name] = {
            "macro_f1": round(float(f1_scores.mean()), 4),
            "macro_f1_std": round(float(f1_scores.std()), 4),
            "accuracy": round(float(acc_scores.mean()), 4),
        }
        print(f"{name:<25} {f1_scores.mean():>9.3f} {f1_scores.std():>7.3f} {acc_scores.mean():>9.3f}")
    return results


def save_confusion_matrix(y_true, y_pred, labels: list[str], out_path: Path) -> list[list[int]]:
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    fig, ax = plt.subplots(figsize=(6, 5))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=labels)
    disp.plot(ax=ax, cmap="Blues", colorbar=False)
    ax.set_title("Confusion Matrix (Held-out Test Set)")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return cm.tolist()


def main() -> None:
    data = load_dataset()
    print(f"Dataset: {len(data)} rows after cleaning\n")

    train_text, test_text, train_labels, test_labels = train_test_split(
        data["text"],
        data["category"],
        test_size=TEST_SIZE,
        stratify=data["category"],
        random_state=RANDOM_STATE,
    )

    cv_results = compare_with_cross_validation(train_text, train_labels)

    pipelines = candidate_pipelines()
    baseline = pipelines["baseline_most_frequent"].fit(train_text, train_labels)
    baseline_pred = baseline.predict(test_text)

    model = pipelines[DEPLOYED_MODEL].fit(train_text, train_labels)
    predictions = model.predict(test_text)

    print(f"\nFinal evaluation of {DEPLOYED_MODEL} on the test set:\n")
    print(classification_report(test_labels, predictions, digits=3))

    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    model_path = ARTIFACTS / "category_model.joblib"
    joblib.dump(model, model_path, compress=3)

    labels = sorted(data["category"].unique().tolist())
    cm_list = save_confusion_matrix(test_labels, predictions, labels, ARTIFACTS / "confusion_matrix.png")

    mask = predictions != test_labels
    mistakes_df = pd.DataFrame(
        {
            "text": test_text[mask],
            "true_category": test_labels[mask],
            "predicted_category": predictions[mask],
        }
    )
    mistakes_df.to_csv(ARTIFACTS / "misclassified.csv", index=False)

    metrics = {
        "model": DEPLOYED_MODEL,
        "sklearn_version": sklearn.__version__,
        "total_rows": len(data),
        "train_rows": len(train_text),
        "test_rows": len(test_text),
        "random_state": RANDOM_STATE,
        "labels": labels,
        "cross_validation": cv_results,
        "baseline_test": {
            "accuracy": round(float(accuracy_score(test_labels, baseline_pred)), 4),
            "macro_f1": round(float(f1_score(test_labels, baseline_pred, average="macro", zero_division=0)), 4),
        },
        "test": {
            "accuracy": round(float(accuracy_score(test_labels, predictions)), 4),
            "macro_f1": round(float(f1_score(test_labels, predictions, average="macro")), 4),
            "classification_report": classification_report(test_labels, predictions, output_dict=True),
            "confusion_matrix": cm_list,
        },
    }
    (ARTIFACTS / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"Saved model to {model_path} ({model_path.stat().st_size // 1024} KB)")
    print(f"Saved metrics, confusion matrix and {len(mistakes_df)} mistakes to {ARTIFACTS}")


if __name__ == "__main__":
    main()
