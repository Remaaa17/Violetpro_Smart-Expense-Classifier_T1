"""
Build the compact model for the Flutter app: one JSON file, works offline.

Same training data and preprocessing as the API model, with fewer features and
weights rounded to whole numbers, so it stays near 1 MB.

Usage: python -m scripts.export_mobile_model
"""

import json
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_union

from scripts.train_model import new_model, training_data
from src.pipeline import ASK_FOR_DETAILS
from src.spelling import CORRECTIONS, correct_spelling
from src.text import _VAGUE_WORDS, normalize
from tests.handwritten import load as handwritten, load_all

APP = Path(__file__).resolve().parent.parent / "flutter_expense_app"


def main():
    df = training_data()
    words = TfidfVectorizer(max_features=6_000, min_df=3, max_df=0.9, sublinear_tf=True)
    chars = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), max_features=14_000, min_df=3, sublinear_tf=True)
    vectorizer, model = make_union(words, chars), new_model()
    model.fit(vectorizer.fit_transform(df["text"]), df["category"])

    scale = np.abs(model.coef_).max() / 999
    weights = np.rint(model.coef_ / scale).astype(int)

    def classify(text):
        features = vectorizer.transform([normalize(correct_spelling(text, guess=False)[0])])
        scores = np.asarray(features @ (weights.T * scale))[0] + model.intercept_
        chances = np.exp(scores - scores.max())
        chances /= chances.sum()
        return model.classes_[chances.argmax()], float(chances.max())

    def part(v):
        return {"terms": v.get_feature_names_out().tolist(), "idf": v.idf_.round(3).tolist()}

    for v in (words, chars):  # the exact idf values the app will read
        v.idf_ = v.idf_.round(3)
    cases = load_all()
    results = [(text, category, *classify(text)) for text, category in cases]
    accuracy = round(np.mean([category == got for _, category, got, _ in results]) * 100, 1)
    blind = round(np.mean([classify(t)[0] == c for t, c in handwritten("blind")]) * 100, 1)
    everyday = round(np.mean([classify(t)[0] == c for t, c in handwritten("everyday")]) * 100, 1)

    model_file = APP / "assets" / "expense_model.json"
    model_file.write_text(json.dumps({
        "accuracy_handwritten": accuracy,
        "categories": model.classes_.tolist(),
        "corrections": CORRECTIONS,
        "vague_words": sorted(_VAGUE_WORDS),
        "ask_for_details": ASK_FOR_DETAILS,
        "words": part(words),
        "chars": {**part(chars), "min": 2, "max": 4},
        "scale": float(scale),
        "weights": weights.tolist(),
        "intercept": model.intercept_.round(5).tolist(),
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # The app's own test compares its answers with these.
    (APP / "test" / "python_answers.json").write_text(json.dumps(
        [{"text": t, "category": got, "confidence": round(p, 4)} for t, _, got, p in results],
        ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{model_file.name}: {model_file.stat().st_size / 1e6:.2f} MB, "
          f"new sentences {blind}%, handwritten {accuracy}%, everyday {everyday}%")


if __name__ == "__main__":
    main()
