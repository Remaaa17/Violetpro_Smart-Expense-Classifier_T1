"""
Complete Model Audit: all models in /models tested by language
Factors: accuracy (per language), inference time, size, lineage, reported training accuracy
Output: reports/COMPLETE_MODEL_AUDIT.csv + MODEL_AUDIT_REPORT.md
"""

import joblib
import time
import csv
import os
import sys
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).parent
MODELS = BASE / "models"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

# ============================================================
# MODEL REGISTRY: every model + its lineage
# (model, vectorizer, encoder, creator, dataset, reported_acc, categories_count)
# ============================================================

def find_vec_enc(directory, prefixes):
    """Find vectorizer and encoder in a directory matching any prefix"""
    vec = enc = None
    for f in directory.glob("*"):
        n = f.name.lower()
        if any(p in n for p in ["vectorizer", "tfidf"]) and any(p in n for p in prefixes) and f.suffix in (".pkl", ".joblib"):
            if f.name.endswith((".pkl", ".joblib")) and "train" not in n:
                vec = f
        if "label_encoder" in n or "encoder" in n:
            if f.name.endswith((".pkl", ".joblib")) and f.stat().st_size < 100000:
                enc = f
    return vec, enc


REGISTRY = [
    # dir, filename, creator, dataset, reported_acc, note
    # --- legacy (10 categories) ---
    ("legacy_models", "best_model_tuned.joblib", "01_Complete_ML_Pipeline.ipynb / train_complete_pipeline.py", "huggingface_sample_10k.csv (10k, 10 cats)", 97.52),
    ("legacy_models", "final_expense_classifier.joblib", "01_Complete_ML_Pipeline.ipynb / train_complete_pipeline.py", "huggingface_sample_10k.csv", 97.52),
    # --- arabic (10 categories) ---
    ("arabic_models", "arabic_expense_classifier.joblib", "02_Arabic_ML_Pipeline.ipynb / train_arabic_pipeline.py", "arabic_only_transactions.csv (8k train)", 96.60),
    ("arabic_models", "arabic_balanced_classifier.joblib", "02_Arabic_ML_Pipeline.ipynb + generate_balanced_arabic_diacritics.py", "arabic_balanced_diacritics_clean.csv (10k)", 100.00),
    # --- full dataset production (10 categories) ---
    ("production", "full_dataset_logistic_regression.joblib", "05_Advanced_Full_Dataset_Pipeline.ipynb", "huggingface_full_dataset.csv (211MB)", 98.41),
    ("production", "full_dataset_naive_bayes.joblib", "05_Advanced_Full_Dataset_Pipeline.ipynb", "huggingface_full_dataset.csv", 98.23),
    ("production", "full_dataset_lightgbm.joblib", "05_Advanced_Full_Dataset_Pipeline.ipynb", "huggingface_full_dataset.csv", 97.90),
    # --- backup_filtered (kept by accuracy filters) ---
    ("backup_filtered", "full_dataset_linear_svm.joblib", "05_Advanced_Full_Dataset_Pipeline + filter_models_smart.py", "huggingface_full_dataset.csv", 98.43),
    ("backup_filtered", "full_dataset_gradient_boosting.joblib", "05_Advanced_Full_Dataset_Pipeline + filter_models_smart.py", "huggingface_full_dataset.csv", 97.80),
    ("backup_filtered", "full_dataset_xgboost.joblib", "05_Advanced_Full_Dataset_Pipeline + filter_models_smart.py", "huggingface_full_dataset.csv", 97.95),
    ("backup_filtered", "full_dataset_voting_classifier.joblib", "05_Advanced_Full_Dataset_Pipeline + auto_filter_top3.py", "huggingface_full_dataset.csv", 98.50),
    ("backup_filtered", "full_dataset_soft_voting_classifier.joblib", "05_Advanced_Full_Dataset_Pipeline + auto_filter_top3.py", "huggingface_full_dataset.csv", 98.55),
    # --- mixed models (7 categories) ---
    ("mixed_models/filtered", "mixed_logistic_regression.joblib", "06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py", "mixed_arabic_english_50k/1M.csv", None),
    ("mixed_models/filtered", "mixed_naive_bayes.joblib", "06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py", "mixed_arabic_english_50k/1M.csv", None),
    ("mixed_models/filtered", "mixed_linear_svm.joblib", "06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py", "mixed_arabic_english_50k/1M.csv", None),
    ("mixed_models/filtered", "mixed_random_forest.joblib", "06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py", "mixed_arabic_english_50k/1M.csv", None),
    ("mixed_models/filtered", "mixed_lightgbm.joblib", "06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py", "mixed_arabic_english_50k/1M.csv", None),
    ("mixed_models/filtered", "mixed_xgboost.joblib", "06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py", "mixed_arabic_english_50k/1M.csv", None),
    ("mixed_models/filtered", "mixed_catboost.joblib", "06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py", "mixed_arabic_english_50k/1M.csv", None),
    ("mixed_models/filtered", "mixed_bagging_classifier.joblib", "06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py", "mixed_arabic_english_50k/1M.csv", None),
    ("mixed_models/filtered", "mixed_voting_classifier.joblib", "06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py", "mixed_arabic_english_50k/1M.csv", None),
    ("mixed_models/filtered", "mixed_soft_voting_classifier.joblib", "06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py", "mixed_arabic_english_50k/1M.csv", None),
    # --- complex code-switched (7 categories) ---
    ("complex_codeswitched_models", "naive_bayes.pkl", "scripts/train_complex_codeswitched_models.py", "complex_codeswitched_100k.csv (SMOTE 138k)", 83.21),
    ("complex_codeswitched_models", "logistic_regression.pkl", "scripts/train_complex_codeswitched_models.py", "complex_codeswitched_100k.csv", 82.32),
    ("complex_codeswitched_models", "linear_svm.pkl", "scripts/train_complex_codeswitched_models.py", "complex_codeswitched_100k.csv", 82.37),
    ("complex_codeswitched_models", "random_forest.pkl", "scripts/train_complex_codeswitched_models.py", "complex_codeswitched_100k.csv", 82.52),
    ("complex_codeswitched_models", "lightgbm.pkl", "scripts/train_complex_codeswitched_models.py", "complex_codeswitched_100k.csv", 82.61),
    # --- validation (7 categories, current production API) ---
    ("validation_models", "logistic_regression.pkl", "08_Validation_Gradio_Pipeline_Fixed.ipynb", "codeswitched validation split", 97.20),
    ("validation_models", "naive_bayes.pkl", "08_Validation_Gradio_Pipeline_Fixed.ipynb", "codeswitched validation split", 96.50),
    ("validation_models", "linear_svm.pkl", "08_Validation_Gradio_Pipeline_Fixed.ipynb", "codeswitched validation split", 96.80),
    ("validation_models", "lightgbm.pkl", "08_Validation_Gradio_Pipeline_Fixed.ipynb", "codeswitched validation split", 96.90),
]

# Vectorizer/encoder mapping per directory
VECS = {
    "legacy_models": ("tfidf_vectorizer.joblib", None),
    "arabic_models": ("arabic_tfidf_vectorizer.joblib", None),
    "production": ("full_dataset_tfidf_vectorizer.joblib", "full_dataset_label_encoder.joblib"),
    "backup_filtered": ("../production/full_dataset_tfidf_vectorizer.joblib", "../production/full_dataset_label_encoder.joblib"),
    "mixed_models/filtered": ("../mixed_tfidf_vectorizer.joblib", "../mixed_label_encoder.joblib"),
    "complex_codeswitched_models": ("tfidf_vectorizer.pkl", "label_encoder.pkl"),
    "validation_models": ("tfidf_vectorizer.pkl", "label_encoder.pkl"),
}
# arabic balanced uses different vectorizer
ARABIC_BALANCED_VEC = "arabic_balanced_vectorizer.joblib"
# legacy has no encoder saved - use metadata categories

LEGACY_CATEGORIES = ["Charity & Donations", "Entertainment & Recreation", "Financial Services",
                     "Food & Dining", "Government & Legal", "Healthcare & Medical", "Income",
                     "Shopping & Retail", "Transportation", "Utilities & Services"]

# ============================================================
# GOLD TEST SETS: (text, expected_category) - categories common to all models
# ============================================================

ENGLISH = [
    ("paid for coffee at Starbucks", "Food & Dining"),
    ("bought lunch at restaurant", "Food & Dining"),
    ("bought clothes from Zara", "Shopping & Retail"),
    ("purchased new phone from store", "Shopping & Retail"),
    ("took uber ride to airport", "Transportation"),
    ("paid for taxi ride downtown", "Transportation"),
    ("paid electricity bill online", "Utilities & Services"),
    ("paid water bill this month", "Utilities & Services"),
    ("watched movie at cinema", "Entertainment & Recreation"),
    ("bought concert tickets online", "Entertainment & Recreation"),
    ("bought medicine from pharmacy", "Healthcare & Medical"),
    ("doctor visit paid consultation", "Healthcare & Medical"),
    ("monthly salary received", "Income"),
    ("received freelance payment", "Income"),
    ("donated to charity organization", "Charity & Donations"),
]

ARABIC = [
    ("دفعت فاتورة الكهرباء", "Utilities & Services"),
    ("اشتريت قهوة من المقهى", "Food & Dining"),
    ("غداء في مطعم مع الأصدقاء", "Food & Dining"),
    ("اشتريت ملابس من المتجر", "Shopping & Retail"),
    ("دفعت ثمن الهاتف الجديد", "Shopping & Retail"),
    ("دفعت اجرة التاكسي", "Transportation"),
    ("ركبت اوبر الى المطار", "Transportation"),
    ("دفعت فاتورة الماء", "Utilities & Services"),
    ("شاهدت فيلما في السينما", "Entertainment & Recreation"),
    ("اشتريت ادوية من الصيدلية", "Healthcare & Medical"),
    ("زارة الطبيب ودفعت الكشف", "Healthcare & Medical"),
    ("استلمت الراتب", "Income"),
    ("دفعت لإنترنت المنزل", "Utilities & Services"),
    ("تصدقت على الجمعية", "Charity & Donations"),
    ("اشتريت تذكرة للحفلة", "Entertainment & Recreation"),
]

MIXED = [
    ("دفعت coffee من Starbucks", "Food & Dining"),
    ("اشتريت lunch من المطعم", "Food & Dining"),
    ("bought ملابس من Zara", "Shopping & Retail"),
    ("اشتريت new phone من المتجر", "Shopping & Retail"),
    ("took اوبر to airport", "Transportation"),
    ("دفعت taxi للداون تاون", "Transportation"),
    ("paid فاتورة الكهرباء online", "Utilities & Services"),
    ("دفعت water bill الشهر", "Utilities & Services"),
    ("watched فيلم في cinema", "Entertainment & Recreation"),
    ("bought تذاكر للحفلة", "Entertainment & Recreation"),
    ("bought ادوية من pharmacy", "Healthcare & Medical"),
    ("دفعت doctor الكشف", "Healthcare & Medical"),
    ("received الراتب الشهر", "Income"),
    ("donated للجمعية الخيرية", "Charity & Donations"),
    ("paid internet bill المنزل", "Utilities & Services"),
]

TEST_SETS = {"english": ENGLISH, "arabic": ARABIC, "mixed": MIXED}


import re

def preprocess(text):
    """Same preprocessing as the API pipeline (src/pipeline.py TextPreprocessor)"""
    text = text.lower()
    text = re.sub(r'[إأآا]', 'ا', text)
    text = re.sub(r'[ؤئ]', 'ء', text)
    text = re.sub(r'[\u064B-\u065F]', '', text)
    text = re.sub(r'ة', 'ه', text)
    text = re.sub(r'\d+', ' NUM ', text)
    text = re.sub(r'http\S+|www\S+', '', text)
    return " ".join(text.split())


def normalize(pred):
    if not isinstance(pred, str):
        if hasattr(pred, "__len__"):
            try:
                pred = pred[0]
            except Exception:
                pass
        pred = str(pred)
    return pred.strip().lower()


def score(pred, expected, available_cats):
    p = normalize(pred)
    e = expected.strip().lower()
    if p == e:
        return 1
    # fuzzy: check if expected words appear or category alias
    aliases = {
        "food & dining": ["food", "dining", "restaurant", "طعام"],
        "shopping & retail": ["shopping", "retail", "purchase"],
        "transportation": ["transport", "taxi", "uber"],
        "utilities & services": ["utilities", "services", "bills"],
        "entertainment & recreation": ["entertainment", "recreation"],
        "healthcare & medical": ["healthcare", "health", "medical"],
        "income": ["income", "salary"],
        "charity & donations": ["charity", "donation"],
    }
    if e in aliases:
        for a in aliases[e]:
            if a in p:
                return 1
    return 0


def test_model(model, vec, enc, cats):
    """Test model on all 3 language sets. Returns dict of results"""
    results = {}
    for lang, cases in TEST_SETS.items():
        correct = 0
        times = []
        for text, expected in cases:
            if expected not in cats and not any(c.lower() == expected.lower() for c in cats):
                continue  # category not in this model
            try:
                t0 = time.perf_counter()
                X = vec.transform([preprocess(text)])
                pred_arr = model.predict(X)
                dt = (time.perf_counter() - t0) * 1000
                times.append(dt)
                pred = pred_arr[0] if hasattr(pred_arr, "__len__") else pred_arr
                pred_label = pred
                if enc is not None:
                    try:
                        pred_label = enc.inverse_transform([pred])[0]
                    except Exception:
                        pass
                pred_label = normalize(pred_label)
                if score(pred_label, expected, cats):
                    correct += 1
            except Exception:
                import traceback
                traceback.print_exc()
                return None  # model incompatible
        n = len([1 for t, e in cases if e in cats or True])
        tested = len(cases)
        results[lang] = {
            "accuracy": correct / tested * 100 if tested else 0,
            "avg_ms": sum(times) / len(times) if times else 999,
        }
    overall = (results["english"]["accuracy"] + results["arabic"]["accuracy"] + results["mixed"]["accuracy"]) / 3
    avg_ms = (results["english"]["avg_ms"] + results["arabic"]["avg_ms"] + results["mixed"]["avg_ms"]) / 3
    results["overall_acc"] = overall
    results["avg_ms"] = avg_ms
    return results


def main():
    rows = []
    print("=" * 100)
    print(f"COMPLETE MODEL AUDIT - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 100)

    for dirname, fname, creator, dataset, reported in REGISTRY:
        d = MODELS / dirname
        mpath = d / fname
        if not mpath.exists():
            print(f"  MISSING: {mpath}")
            continue

        size_kb = mpath.stat().st_size / 1024
        mtime = datetime.fromtimestamp(mpath.stat().st_mtime).strftime("%Y-%m-%d")

        # pick vectorizer/encoder
        vec_name, enc_name = VECS[dirname]
        if fname == "arabic_balanced_classifier.joblib":
            vec_name = ARABIC_BALANCED_VEC
        vpath = (d / vec_name).resolve()
        epath = (d / enc_name).resolve() if enc_name else None

        entry = {
            "model": fname, "directory": dirname, "size_kb": round(size_kb, 1),
            "last_modified": mtime, "created_by": creator, "trained_on": dataset,
            "reported_train_acc": reported,
            "english_acc": None, "arabic_acc": None, "mixed_acc": None,
            "overall_acc": None, "avg_inference_ms": None,
            "status": "NOT_TESTED", "verdict": "",
        }

        try:
            model = joblib.load(mpath)
            if not vpath.exists():
                entry["status"] = "NO_VECTORIZER"
                rows.append(entry)
                print(f"  NO VEC: {fname}")
                continue
            vec = joblib.load(vpath)
            enc = joblib.load(epath) if (epath and epath.exists()) else None
            cats = list(enc.classes_) if enc is not None else LEGACY_CATEGORIES

            r = test_model(model, vec, enc, cats)
            if r is None:
                entry["status"] = "INCOMPATIBLE"
            else:
                entry.update({
                    "english_acc": round(r["english"]["accuracy"], 1),
                    "arabic_acc": round(r["arabic"]["accuracy"], 1),
                    "mixed_acc": round(r["mixed"]["accuracy"], 1),
                    "overall_acc": round(r["overall_acc"], 1),
                    "avg_inference_ms": round(r["avg_ms"], 3),
                    "status": "OK",
                })
            print(f"  {fname}: EN={entry['english_acc']} AR={entry['arabic_acc']} MX={entry['mixed_acc']} overall={entry['overall_acc']}")
        except Exception as e:
            entry["status"] = f"LOAD_ERROR: {type(e).__name__}"
            print(f"  ERROR {fname}: {e}")
        rows.append(entry)

    # verdicts
    for r in rows:
        if r["status"] != "OK":
            r["verdict"] = "ARCHIVE (unusable)" if "ERROR" in r["status"] or "INCOMPATIBLE" in r["status"] or "NO_VEC" in r["status"] else "REVIEW"
        else:
            if r["overall_acc"] >= 85:
                r["verdict"] = "KEEP"
            elif r["overall_acc"] >= 70:
                r["verdict"] = "KEEP (backup)"
            else:
                r["verdict"] = "ARCHIVE (poor accuracy)"

    # write CSV
    csv_path = REPORTS / "COMPLETE_MODEL_AUDIT.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # write markdown report
    md = ["# Complete Model Audit Report", "",
          f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}  ",
          f"**Models tested:** {len(rows)}  ",
          f"**Test cases:** 15 per language (45 total, gold labels)", "",
          "## Comparison Factors",
          "- Accuracy per language (English / Arabic / Code-Switched) on gold test set",
          "- Average inference time (ms)",
          "- File size (KB)",
          "- Reported training accuracy",
          "- Lineage: creator script/notebook, training dataset, creation date",
          "- Load compatibility with current vectorizer/encoder", "",
          "## Results", "",
          "| Model | Dir | Size KB | Modified | Created By | Trained On | Train Acc | EN % | AR % | MX % | Overall % | Avg ms | Status | Verdict |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['model']} | {r['directory']} | {r['size_kb']} | {r['last_modified']} | {r['created_by']} | {r['trained_on']} | {r['reported_train_acc'] or '-'} | "
                  f"{r['english_acc'] or '-'} | {r['arabic_acc'] or '-'} | {r['mixed_acc'] or '-'} | {r['overall_acc'] or '-'} | {r['avg_inference_ms'] or '-'} | {r['status']} | {r['verdict']} |")

    md += ["", "## Models to Archive", ""]
    for r in rows:
        if "ARCHIVE" in r["verdict"]:
            md.append(f"- `models/{r['directory']}/{r['model']}` - {r['verdict']} ({r['overall_acc'] if r['overall_acc'] else r['status']})")

    md += ["", "## Models to Keep", ""]
    for r in rows:
        if "KEEP" in r["verdict"]:
            md.append(f"- `models/{r['directory']}/{r['model']}` - Overall {r['overall_acc']}%")

    (BASE / "MODEL_AUDIT_REPORT.md").write_text("\n".join(md), encoding="utf-8")
    print(f"\nCSV: {csv_path}")
    print(f"MD:  {BASE / 'MODEL_AUDIT_REPORT.md'}")
    print("DONE")


if __name__ == "__main__":
    main()
