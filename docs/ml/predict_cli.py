"""CLI helper to predict category probabilities for an issue title and description."""

import sys
from pathlib import Path
import joblib
from app.ml.text import combine_text

MODEL_FILE = Path("ml/artifacts/category_model.joblib")


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: python -m ml.predict_cli <title> <description>")
        sys.exit(1)
    model = joblib.load(MODEL_FILE)
    text = combine_text(sys.argv[1], sys.argv[2])
    probabilities = model.predict_proba([text])[0]
    ranked = sorted(zip(model.classes_, probabilities, strict=True), key=lambda p: p[1], reverse=True)
    for category, prob in ranked:
        print(f"{category:<15} {prob:6.1%}")


if __name__ == "__main__":
    main()
