"""
Benchmark the 3 specific models from the notes:
1. English  - Linear SVM        (~98%)
2. Arabic   - Logistic Regression (~96%)
3. Mixed    - Naive Bayes         (82-83%)
"""

import joblib
import time
from pathlib import Path

BASE = Path(__file__).parent

specs = [
    {
        "label":    "English - Linear SVM",
        "reported": "98%",
        "notebook": "08_Validation_Gradio_Pipeline_Fixed.ipynb",
        "dataset":  "codeswitched validation split",
        "model":    "models/validation_models/linear_svm.pkl",
        "vec":      "models/validation_models/tfidf_vectorizer.pkl",
        "enc":      "models/validation_models/label_encoder.pkl",
        "pipeline": False,
        "text":     "paid for coffee at Starbucks",
    },
    {
        "label":    "Arabic - Logistic Regression",
        "reported": "96%",
        "notebook": "02_Arabic_ML_Pipeline.ipynb / train_arabic_pipeline.py",
        "dataset":  "arabic_only_transactions.csv (8k train)",
        "model":    "models/arabic_models/arabic_expense_classifier.joblib",
        "vec":      None,       # pipeline has vectorizer built-in
        "enc":      None,
        "pipeline": True,
        "text":     "دفعت فاتورة الكهرباء",
    },
    {
        "label":    "Mixed - Naive Bayes",
        "reported": "82-83%",
        "notebook": "scripts/train_complex_codeswitched_models.py",
        "dataset":  "complex_codeswitched_100k.csv (SMOTE balanced to 138k)",
        "model":    "models/complex_codeswitched_models/naive_bayes.pkl",
        "vec":      "models/complex_codeswitched_models/tfidf_vectorizer.pkl",
        "enc":      "models/complex_codeswitched_models/label_encoder.pkl",
        "pipeline": False,
        "text":     "اشتريت coffee من Starbucks دفعت fifty pounds",
    },
]

# Training times from reports (extracted from CSVs)
TRAIN_TIMES = {
    "English - Linear SVM":        "91.5 s  (from complex_cs report) / 1.5 min (full_dataset report)",
    "Arabic - Logistic Regression": "not recorded in reports (run via train_arabic_pipeline.py ~Nov 16 2026)",
    "Mixed - Naive Bayes":          "0.12 s (from complex_cs model_comparison.csv)",
}

REPS = 100

print("=" * 90)
print("MODEL BENCHMARK - 3 KEY MODELS")
print("=" * 90)

for s in specs:
    mp = BASE / s["model"]
    size_kb = round(mp.stat().st_size / 1024, 1)
    model = joblib.load(mp)

    if s["pipeline"]:
        def run(t, m=model): return m.predict([t])
    else:
        vec = joblib.load(BASE / s["vec"])
        def run(t, m=model, v=vec): return m.predict(v.transform([t]))

    # warm-up pass
    run(s["text"])

    times = []
    for _ in range(REPS):
        t0 = time.perf_counter()
        run(s["text"])
        times.append((time.perf_counter() - t0) * 1000)

    avg_ms = round(sum(times) / len(times), 3)
    min_ms = round(min(times), 3)
    max_ms = round(max(times), 3)

    print(f"\nModel         : {s['label']}")
    print(f"Reported Acc  : {s['reported']}")
    print(f"File size     : {size_kb} KB")
    print(f"Response time : avg {avg_ms} ms  |  min {min_ms} ms  |  max {max_ms} ms  ({REPS} reps)")
    print(f"Training time : {TRAIN_TIMES[s['label']]}")
    print(f"Created by    : {s['notebook']}")
    print(f"Trained on    : {s['dataset']}")

import csv

print("\n" + "=" * 90)
print("SUMMARY TABLE")
print("=" * 90)
print(f"{'Model':<32} {'Acc':>6} {'Size KB':>8} {'Avg ms':>8} {'Train time'}")
print("-" * 90)

rows = []
for s in specs:
    mp = BASE / s["model"]
    size_kb = round(mp.stat().st_size / 1024, 1)
    model = joblib.load(mp)
    if s["pipeline"]:
        def run(t, m=model): return m.predict([t])
    else:
        vec = joblib.load(BASE / s["vec"])
        def run(t, m=model, v=vec): return m.predict(v.transform([t]))
    run(s["text"])
    times = []
    for _ in range(50):
        t0 = time.perf_counter()
        run(s["text"])
        times.append((time.perf_counter() - t0) * 1000)
    avg = round(sum(times) / len(times), 3)
    min_t = round(min(times), 3)
    max_t = round(max(times), 3)
    tt = TRAIN_TIMES[s["label"]].split("(")[0].strip()
    print(f"{s['label']:<32} {s['reported']:>6} {size_kb:>8} {avg:>8} {tt}")
    rows.append({
        "model":           s["label"],
        "reported_acc":    s["reported"],
        "size_kb":         size_kb,
        "avg_response_ms": avg,
        "min_response_ms": min_t,
        "max_response_ms": max_t,
        "training_time":   TRAIN_TIMES[s["label"]],
        "created_by":      s["notebook"],
        "trained_on":      s["dataset"],
    })

print("=" * 90)

# Save CSV
csv_path = BASE / "reports" / "BENCHMARK_3MODELS.csv"
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"\nSaved: {csv_path}")
