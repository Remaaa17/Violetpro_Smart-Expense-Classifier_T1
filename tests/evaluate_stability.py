"""
How stable and how realistic is the model?

1. Retrain 5 times on different data and compare.
2. Add one typo to every test sentence.
3. Test on a kind of data the model has never seen.
4. Check that low confidence really means "probably wrong" (this sets SURE in src/pipeline.py).

5. Hide everyday things from the training ("stroller", "سونار"): what happens with words it never saw?

Usage: python -m tests.evaluate_stability      (about 5 minutes)
"""
import json
import random
from pathlib import Path
from statistics import mean, stdev

import pandas as pd
from sklearn.pipeline import make_pipeline

from scripts.generate_diverse_dataset import make as make_diverse
from scripts.train_model import load, new_model, new_vectorizer, training_data
from src.pipeline import SURE, ExpenseClassifierPipeline
from src.text import normalize
from tests.handwritten import load as handwritten, load_all

SOURCES = ["diverse_expenses.csv", "realistic_conversational_dataset.csv", "arabic_only_transactions.csv", "universal_dataset_v3.csv"]


def train(df):
    return make_pipeline(new_vectorizer(), new_model()).fit(df["text"], df["category"])


def accuracy(model, cases, change=lambda t: t):
    return (model.predict([normalize(change(t)) for t, _ in cases]) == [c for _, c in cases]).mean() * 100


def add_typo(text, rng):
    """Delete, double or swap one letter."""
    i = rng.randrange(len(text) - 1)
    return rng.choice([text[:i] + text[i + 1:], text[:i] + text[i] + text[i:],
                       text[:i] + text[i + 1] + text[i] + text[i + 2:]])


def main():
    everything, everyday, blind = load_all(), handwritten("everyday"), handwritten("blind")
    runs = {"blind_199": [], "handwritten_all": [], "everyday_100": [], "one_typo_per_sentence": []}
    for seed in range(5):
        model, rng = train(training_data(seed, share=0.85)), random.Random(seed)
        runs["blind_199"].append(accuracy(model, blind))
        runs["handwritten_all"].append(accuracy(model, everything))
        runs["everyday_100"].append(accuracy(model, everyday))
        runs["one_typo_per_sentence"].append(accuracy(model, blind, lambda t: add_typo(t, rng)))
    report = {name: {"mean": round(mean(v), 1), "std": round(stdev(v), 1), "lowest": round(min(v), 1)}
              for name, v in runs.items()}

    frames = {}
    for name in SOURCES:
        df = load(name)
        frames[name] = df.sample(min(len(df), 50_000), random_state=42).assign(
            text=lambda d: d["transaction_description"].map(normalize))
    report["never_seen_source"] = {}
    for name, df in frames.items():
        model = train(pd.concat([f for n, f in frames.items() if n != name]))
        report["never_seen_source"][name] = round((model.predict(df["text"]) == df["category"]).mean() * 100, 1)

    rows = make_diverse()
    rows["text"] = rows["transaction_description"].map(normalize)
    things = sorted(rows["thing"].unique())
    hidden = rows[rows["thing"].isin(random.Random(1).sample(things, len(things) // 5))]
    data = training_data()
    model = train(data[~data["text"].isin(set(hidden["text"]))])
    report["hidden_things"] = round((model.predict(hidden["text"]) == hidden["category"]).mean() * 100, 1)

    pipeline = ExpenseClassifierPipeline()
    results = [(pipeline.predict(t), c) for t, c in blind]
    sure = [r["model_category"] == c for r, c in results if r["confidence"] >= SURE]
    unsure = [r["model_category"] == c for r, c in results if r["confidence"] < SURE]
    report["confidence"] = {
        "sure_above": SURE,
        "answers_kept": f"{len(sure)}/{len(results)}",
        "accuracy_when_sure": round(mean(sure) * 100, 1),
        "mistakes_sent_to_fallback": f"{unsure.count(False)}/{unsure.count(False) + sure.count(False)}",
    }
    out = Path(__file__).parent / "results" / "stability.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
