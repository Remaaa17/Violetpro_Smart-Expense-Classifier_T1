"""
Train the model the API serves.

Data: diverse expenses (54k, the most useful) + realistic conversational (50k) + Egyptian Arabic (10k)
+ a 50k sample of universal v3.
Features: words + character n-grams, so dialect forms and typos still match.

Usage: python -m scripts.train_model      (under a minute)
"""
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
from src.text import normalize  # noqa: E402
from tests.handwritten import load as handwritten, load_all  # noqa: E402

RAW = ROOT / "data" / "raw"
OUT = ROOT / "models" / "universal_final"
SEED = 42


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(RAW / name, encoding="utf-8-sig")[["transaction_description", "category"]].dropna()


def training_data(seed: int = SEED, share: float = 1.0) -> pd.DataFrame:
    """The four sources together, normalised, every sentence once."""
    df = pd.concat([
        load("diverse_expenses.csv").sample(frac=share, random_state=seed),
        load("realistic_conversational_dataset.csv").sample(frac=share, random_state=seed),
        load("arabic_only_transactions.csv").sample(frac=share, random_state=seed),
        load("universal_dataset_v3.csv").sample(int(50_000 * share), random_state=seed),
    ])
    df["text"] = df["transaction_description"].map(normalize)
    # The generators also produced a few of the test sentences: never train on them.
    test_sentences = {normalize(text) for text, _ in load_all() + handwritten("blind")}
    return df[(df["text"].str.len() > 1) & ~df["text"].isin(test_sentences)].drop_duplicates("text")


def new_vectorizer():
    return make_union(
        TfidfVectorizer(ngram_range=(1, 2), max_features=20_000, min_df=3, max_df=0.9, sublinear_tf=True),
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), max_features=60_000, min_df=3, sublinear_tf=True),
    )


def new_model():
    # C=3 is as accurate, but too sure about sentences it does not understand, so fewer mistakes reach the LLM
    return LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced")


def main():
    df = training_data()
    encoder = LabelEncoder()
    y = encoder.fit_transform(df["category"])
    x_train, x_test, y_train, y_test = train_test_split(
        df["text"], y, test_size=0.15, random_state=SEED, stratify=y)

    vectorizer, model = new_vectorizer(), new_model()
    model.fit(vectorizer.fit_transform(x_train), y_train)

    def accuracy(cases):
        predicted = encoder.inverse_transform(model.predict(vectorizer.transform([normalize(t) for t, _ in cases])))
        return round(accuracy_score([c for _, c in cases], predicted) * 100, 1)

    pred = model.predict(vectorizer.transform(x_test))
    metadata = {
        "model_name": "universal_final_logistic_regression",
        "training_date": str(date.today()),
        "sklearn_version": sklearn.__version__,
        "datasets": ["diverse_expenses.csv", "realistic_conversational_dataset.csv", "arabic_only_transactions.csv",
                     "universal_dataset_v3.csv (50k sample)"],
        "train_samples": len(x_train),
        "test_samples": len(x_test),
        # The realistic number: nobody looked at these sentences while improving the model
        "accuracy_blind_199": accuracy(handwritten("blind")),
        # Written by hand too, but already used to compare versions
        "accuracy_handwritten_all": accuracy(load_all()),
        "accuracy_conversational_85": accuracy(handwritten("conversational")),
        "accuracy_everyday_100": accuracy(handwritten("everyday")),
        "accuracy_stress_53": accuracy(handwritten("stress")),
        # Too optimistic: generated sentences repeat the same patterns
        "accuracy_generated_test": round(accuracy_score(y_test, pred) * 100, 1),
        "macro_f1_generated_test": round(f1_score(y_test, pred, average="macro") * 100, 1),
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
