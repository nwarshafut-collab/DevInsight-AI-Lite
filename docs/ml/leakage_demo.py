"""Demonstrate honest evaluation vs. three common data leakage pitfalls."""

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from ml.dataset import load_dataset
from ml.pipelines import tfidf_features


def main() -> None:
    data = load_dataset()
    X_train, X_test, y_train, y_test = train_test_split(
        data["text"], data["category"], test_size=0.20, stratify=data["category"], random_state=42
    )

    honest = Pipeline([("tfidf", tfidf_features()), ("model", LogisticRegression(max_iter=2000, C=10.0, class_weight="balanced"))])
    honest.fit(X_train, y_train)
    honest_f1 = f1_score(y_test, honest.predict(X_test), average="macro")

    vec_leak = tfidf_features().fit(data["text"])
    clf1 = LogisticRegression(max_iter=2000, C=10.0, class_weight="balanced").fit(vec_leak.transform(X_train), y_train)
    leak1_f1 = f1_score(y_test, clf1.predict(vec_leak.transform(X_test)), average="macro")

    X_train_dup = pd.concat([X_train, X_test.iloc[:40]])
    y_train_dup = pd.concat([y_train, y_test.iloc[:40]])
    dup_pipe = Pipeline([("tfidf", tfidf_features()), ("model", LogisticRegression(max_iter=2000, C=10.0, class_weight="balanced"))]).fit(X_train_dup, y_train_dup)
    leak2_f1 = f1_score(y_test, dup_pipe.predict(X_test), average="macro")

    X_train_lbl = X_train + " category=" + y_train
    X_test_lbl = X_test + " category=" + y_test
    lbl_pipe = Pipeline([("tfidf", TfidfVectorizer()), ("model", LogisticRegression(max_iter=2000))]).fit(X_train_lbl, y_train)
    leak3_f1 = f1_score(y_test, lbl_pipe.predict(X_test_lbl), average="macro")

    print(f"{'experiment':<42} {'macro F1':>8}")
    print(f"{'honest evaluation':<42} {honest_f1:>8.3f}")
    print(f"{'leak: vectorizer fitted before the split':<42} {leak1_f1:>8.3f}")
    print(f"{'leak: duplicates across train and test':<42} {leak2_f1:>8.3f}")
    print(f"{'leak: label left inside the input text':<42} {leak3_f1:>8.3f}")


if __name__ == "__main__":
    main()
