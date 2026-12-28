"""
Train the model the API serves.

Data: realistic conversational (50k) + Egyptian Arabic (10k) + a 50k sample of universal v3.
Features: words + character n-grams, so dialect forms and typos still match.
Text goes through the same preprocessing as the API, so training and serving cannot drift apart.

Usage: python scripts/train_final_model.py      (about 2 minutes)
"""
import ast
import csv
import json
import sys
from datetime import date
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_union
from sklearn.preprocessing import LabelEncoder

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.pipeline import InputValidator, TextPreprocessor  # noqa: E402

RAW = ROOT / "data" / "raw"
OUT = ROOT / "models" / "universal_final"
SEED = 42
validator, preprocessor = InputValidator(), TextPreprocessor()


def prepare(text: str) -> str:
    text = validator._clean_text(str(text))
    return preprocessor.preprocess(text, validator._detect_language(text))


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(RAW / name, encoding="utf-8-sig")[["transaction_description", "category"]].dropna()


def handwritten_tests() -> dict:
    """Sentences nobody generated from a template: the honest accuracy."""
    source = (ROOT / "tests" / "05_realworld_test.py").read_text(encoding="utf-8")
    queries = next(ast.literal_eval(n.value) for n in ast.parse(source).body
                   if isinstance(n, ast.Assign) and n.targets[0].id == "QUERIES")
    with open(ROOT / "tests" / "fresh_queries.csv", encoding="utf-8") as f:
        fresh = [(r["text"], r["category"]) for r in csv.DictReader(f)]
    return {"realworld_85": [(q, c) for q, c, *_ in queries], "fresh_100": fresh}


def main():
    df = pd.concat([
        load("realistic_conversational_dataset.csv"),
        load("arabic_only_transactions.csv"),
        load("universal_dataset_v3.csv").sample(50_000, random_state=SEED),
    ])
    df["text"] = df["transaction_description"].map(prepare)
    # Drop repeats so the same sentence cannot sit in both train and test.
    df = df[df["text"].str.len() > 1].drop_duplicates("text")

    encoder = LabelEncoder()
    y = encoder.fit_transform(df["category"])
    x_train, x_test, y_train, y_test = train_test_split(
        df["text"], y, test_size=0.15, random_state=SEED, stratify=y)

    vectorizer = make_union(
        TfidfVectorizer(ngram_range=(1, 2), max_features=20_000, min_df=3, max_df=0.9, sublinear_tf=True),
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), max_features=60_000, min_df=3, sublinear_tf=True),
    )
    model = LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced")
    model.fit(vectorizer.fit_transform(x_train), y_train)

    def accuracy(texts, labels):
        return round(accuracy_score(labels, encoder.inverse_transform(model.predict(vectorizer.transform(texts)))) * 100, 2)

    pred = model.predict(vectorizer.transform(x_test))
    metadata = {
        "model_name": "universal_final_logistic_regression",
        "training_date": str(date.today()),
        "sklearn_version": sklearn.__version__,
        "datasets": ["realistic_conversational_dataset.csv", "arabic_only_transactions.csv",
                     "universal_dataset_v3.csv (50k sample)"],
        "train_samples": len(x_train),
        "test_samples": len(x_test),
        "generated_test_accuracy": round(accuracy_score(y_test, pred) * 100, 2),
        "generated_test_macro_f1": round(f1_score(y_test, pred, average="macro") * 100, 2),
        **{f"{name}_accuracy": accuracy([prepare(q) for q, _ in cases], [c for _, c in cases])
           for name, cases in handwritten_tests().items()},
        "categories": encoder.classes_.tolist(),
    }

    OUT.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, OUT / "model.pkl", compress=3)
    joblib.dump(vectorizer, OUT / "vectorizer.pkl", compress=3)
    joblib.dump(encoder, OUT / "label_encoder.pkl")
    (OUT / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
