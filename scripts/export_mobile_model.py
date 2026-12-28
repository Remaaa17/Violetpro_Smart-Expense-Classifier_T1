"""
Build the Flutter app's model file: one JSON file, works offline.

It holds a smaller model (same training data, fewer features, weights rounded to whole numbers)
and the rules of src/spelling.py, src/text.py and src/pipeline.py, so the app cannot drift apart from Python.

Usage: python -m scripts.export_mobile_model
"""

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_union

from scripts.train_model import new_model, training_data
from src import text as rules
from src.pipeline import ASK_FOR_DETAILS, ExpenseClassifierPipeline
from src.spelling import CORRECTIONS, EXPENSE_WORDS, REAL_WORDS, closest_expense_word
from tests.handwritten import load as handwritten, load_all

APP = Path(__file__).resolve().parent.parent / "flutter_expense_app"

# Checked in the app's own test, besides the handwritten sentences
MORE_CASES = [
    "i bought today some fruits and vegatiables", "medcine from the pharmcy", "elctricity bil", "Breadfast order",
    "lunch at KFC, uber home", "bought coffee and took a taxi, then paid electrcity bill", "paid 1,000 for rent",
    "اشتريت خضار ودفعت فاتورة الكهرباء", "اشتريت وجبة من ماك ودفعت فاتورة النت", "اشتريت حاجة ودفعت فاتورة الكهرباء وركبت اوبر",
    "دفعت KFC وبعدين ركبت Uber", "دفعت وقود للعربية", "اشتريت فاكهة وخضار", "dinner with mom and dad",
    "paid 200", "hello", "123", "???", "asdfgh", "I bought something", "دفعت 200", "اشتريت حاجة", "coffee!!! and   tea",
]


def for_dart(pattern: str) -> str:
    """In Dart, \\w and \\b know only English letters, so spell out what they mean in Python."""
    word = r"[\p{L}\p{N}_]"
    return (pattern.replace(r"\b", f"(?:(?<!{word})(?={word})|(?<={word})(?!{word}))")
            .replace(r"\w", word).replace(r"\d", r"\p{Nd}"))


def app_pipeline(vectorizer, weights, intercept, classes) -> ExpenseClassifierPipeline:
    """The Python pipeline as the phone runs it: the small model, no LLM and no language models."""
    def predict(text):
        scores = np.asarray(vectorizer.transform([text]) @ weights.T)[0] + intercept
        chances = np.exp(scores - scores.max())
        chances /= chances.sum()
        best = np.argsort(chances)[-3:][::-1]
        return {"category": str(classes[best[0]]), "confidence": float(chances[best[0]]),
                "top_3": [{"category": str(classes[i]), "confidence": float(chances[i])} for i in best]}

    pipeline = ExpenseClassifierPipeline.__new__(ExpenseClassifierPipeline)
    pipeline.model = SimpleNamespace(predict=predict)
    pipeline.known_words = vectorizer.transformer_list[0][1].vocabulary_
    pipeline.router = SimpleNamespace(second_opinion=lambda *_: None)
    return pipeline


def main():
    df = training_data()
    words = TfidfVectorizer(max_features=6_000, min_df=3, max_df=0.9, sublinear_tf=True)
    chars = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), max_features=14_000, min_df=3, sublinear_tf=True)
    vectorizer, model = make_union(words, chars), new_model()
    model.fit(vectorizer.fit_transform(df["text"]), df["category"])

    # The exact values the app will read
    scale = float(np.abs(model.coef_).max() / 999)
    weights = np.rint(model.coef_ / scale).astype(int)
    for v in (words, chars):
        v.idf_ = v.idf_.round(3)
    pipeline = app_pipeline(vectorizer, weights * scale, model.intercept_.round(5), model.classes_)

    def accuracy(cases):
        return round(np.mean([pipeline.predict(t)["category"] == c for t, c in cases]) * 100, 1)

    def part(v):
        return {"terms": v.get_feature_names_out().tolist(), "idf": v.idf_.tolist()}

    results = {"new sentences": accuracy(handwritten("blind")), "handwritten": accuracy(load_all())}
    model_file = APP / "assets" / "expense_model.json"
    model_file.write_text(json.dumps({
        "categories": model.classes_.tolist(),
        "corrections": CORRECTIONS,
        "expense_words": sorted(EXPENSE_WORDS),
        # Only the correct words that look like an expense word: the others are never changed anyway
        "real_words": sorted(w for w in REAL_WORDS if closest_expense_word(w)),
        "vague_words": sorted(rules._VAGUE_WORDS),
        "separator": for_dart(rules._SEPARATOR.pattern),
        "arabic_and": for_dart(rules._WAW.pattern),
        "ask_for_details": ASK_FOR_DETAILS,
        "words": part(words),
        "chars": {**part(chars), "min": 2, "max": 4},
        "scale": scale,
        "weights": weights.tolist(),
        "intercept": model.intercept_.round(5).tolist(),
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # The app's own test compares its answers with these
    cases = [text for text, _ in load_all() + handwritten("blind")] + MORE_CASES
    (APP / "test" / "python_answers.json").write_text(json.dumps([{"text": text, "expenses": [
        {"text": e["original_text"], "corrected": e["corrected_text"], "category": e["category"],
         "confidence": e["confidence"], "message": e["message"]} for e in pipeline.predict_multi(text)]}
        for text in cases], ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{model_file.name}: {model_file.stat().st_size / 1e6:.2f} MB, {len(cases)} test sentences, {results}")


if __name__ == "__main__":
    main()
