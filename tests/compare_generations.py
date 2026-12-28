"""
Compare the main models of the project on the same handwritten sentences.

Usage: python -m tests.compare_generations
"""

import json
import warnings
from pathlib import Path

import joblib

from src.text import normalize
from tests.handwritten import load as handwritten, load_all

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"
OLD = ROOT / "archive" / "models"
EXPERIMENT = ROOT / "archive" / "model_comparison_dec14"

# name, model, vectorizer, labels, accuracy on its own generated test set
GENERATIONS = [
    ("English, 12-model winner", OLD / "backup_filtered/full_dataset_linear_svm.joblib",
     OLD / "production/full_dataset_tfidf_vectorizer.joblib", OLD / "production/full_dataset_label_encoder.joblib", 98.4),
    ("Code-switched, Naive Bayes", MODELS / "complex_codeswitched_models/naive_bayes.pkl",
     MODELS / "complex_codeswitched_models/tfidf_vectorizer.pkl", MODELS / "complex_codeswitched_models/label_encoder.pkl", 83.2),
    ("First universal model", OLD / "universal/universal_logistic_regression.pkl",
     OLD / "universal/universal_tfidf_vectorizer.pkl", OLD / "universal/universal_label_encoder.pkl", 99.9),
    ("Conversational model", EXPERIMENT / "trained/realistic/logistic_regression.pkl",
     EXPERIMENT / "prepared/realistic/tfidf.pkl", EXPERIMENT / "prepared/realistic/label_encoder.pkl", 100.0),
    ("Model of 15 December", OLD / "universal_final_15dec/model.pkl",
     OLD / "universal_final_15dec/vectorizer.pkl", OLD / "universal_final_15dec/label_encoder.pkl", 99.8),
    ("Final model", MODELS / "universal_final/model.pkl",
     MODELS / "universal_final/vectorizer.pkl", MODELS / "universal_final/label_encoder.pkl", 99.7),
]


def accuracy(model, vectorizer, labels, cases):
    predicted = labels.inverse_transform(model.predict(vectorizer.transform([normalize(t) for t, _ in cases])))
    return round(sum(p == c for p, (_, c) in zip(predicted, cases)) / len(cases) * 100, 1)


def main():
    warnings.filterwarnings("ignore")
    report = []
    for name, *files, generated in GENERATIONS:
        parts = [joblib.load(f) for f in files]
        report.append({"name": name, "generated": generated, "blind": accuracy(*parts, handwritten("blind")),
                       "handwritten": accuracy(*parts, load_all()),
                       "everyday": accuracy(*parts, handwritten("everyday"))})
    out = ROOT / "tests" / "results" / "generations.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
