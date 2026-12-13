"""
Step 1 — Data Preparation
=========================
For each of the 3 datasets:
  1. Load full CSV
  2. Clean text (same preprocessing as API)
  3. Encode labels
  4. Stratified 70/15/15 split
  5. TF-IDF fit on train only  (no leakage)
  6. SMOTE on train if imbalance ratio > 3x
  7. Save prepared data to tests/prepared/<dataset_name>/

Fast: TF-IDF max_features=6000, min_df=3
Regularization: handled in 02_train_models.py
"""

import os, re, time, joblib, json
import numpy as np
import pandas as pd
from pathlib import Path
from collections import Counter

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder

try:
    from imblearn.over_sampling import SMOTE
    SMOTE_OK = True
except ImportError:
    SMOTE_OK = False
    print("imbalanced-learn not installed — SMOTE disabled")

BASE    = Path(__file__).parent.parent
OUT_DIR = Path(__file__).parent / "prepared"
OUT_DIR.mkdir(exist_ok=True)

DATASETS = {
    "v1": BASE / "data" / "raw" / "universal_dataset.csv",
    "v2": BASE / "data" / "raw" / "universal_dataset_v2.csv",
    "v3": BASE / "data" / "raw" / "universal_dataset_v3.csv",
}

IMBALANCE_THRESHOLD = 3.0   # apply SMOTE if max/min > this
TFIDF_FEATURES      = 6000
RANDOM_STATE        = 42
MAX_ROWS            = 100_000  # cap per dataset for speed


def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"[ؤئ]", "ء", text)
    text = re.sub(r"[\u064B-\u065F]", "", text)
    text = re.sub(r"ة", "ه", text)
    text = re.sub(r"\d+", "", text)
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[^\w\s\u0600-\u06FF]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def imbalance_ratio(y):
    c = Counter(y)
    return max(c.values()) / min(c.values())


def prepare(name: str, path: Path):
    print(f"\n{'='*60}")
    print(f"Dataset: {name}  ({path.name})")
    print(f"{'='*60}")

    t0 = time.time()
    df = pd.read_csv(path)
    # Cap rows for speed — still keeps realistic distribution via stratified sample
    if len(df) > MAX_ROWS:
        df = df.groupby("category", group_keys=False).apply(
            lambda g: g.sample(min(len(g), MAX_ROWS // df["category"].nunique()),
                               random_state=RANDOM_STATE)
        ).reset_index(drop=True)
        print(f"  Sampled : {len(df):,} rows (capped from full dataset)")
    else:
        print(f"  Loaded  : {len(df):,} rows")

    # Clean
    df["clean"] = df["transaction_description"].apply(clean_text)
    df = df[df["clean"].str.len() > 1].reset_index(drop=True)
    print(f"  Cleaned : {len(df):,} rows remain")

    # Encode
    le = LabelEncoder()
    y  = le.fit_transform(df["category"])
    X  = df["clean"].values
    print(f"  Classes : {list(le.classes_)}")

    # Split 70/15/15
    X_tr, X_tmp, y_tr, y_tmp = train_test_split(
        X, y, test_size=0.30, random_state=RANDOM_STATE, stratify=y)
    X_val, X_te, y_val, y_te = train_test_split(
        X_tmp, y_tmp, test_size=0.50, random_state=RANDOM_STATE, stratify=y_tmp)

    print(f"  Train   : {len(X_tr):,}  Val: {len(X_val):,}  Test: {len(X_te):,}")

    # TF-IDF — fit ONLY on train
    tfidf = TfidfVectorizer(
        max_features=TFIDF_FEATURES,
        ngram_range=(1, 2),
        min_df=3,
        max_df=0.90,
        sublinear_tf=True
    )
    X_tr_tfidf  = tfidf.fit_transform(X_tr)
    X_val_tfidf = tfidf.transform(X_val)
    X_te_tfidf  = tfidf.transform(X_te)
    print(f"  TF-IDF  : {X_tr_tfidf.shape[1]:,} features")

    # SMOTE on train if imbalanced
    smote_applied = False
    ir = imbalance_ratio(y_tr)
    print(f"  Imbalance ratio (train): {ir:.1f}x", end="")
    if ir > IMBALANCE_THRESHOLD and SMOTE_OK:
        sm = SMOTE(random_state=RANDOM_STATE, k_neighbors=3)
        X_tr_tfidf, y_tr = sm.fit_resample(X_tr_tfidf, y_tr)
        smote_applied = True
        print(f"  → SMOTE applied → {X_tr_tfidf.shape[0]:,} samples")
    else:
        print(f"  → no SMOTE needed" if ir <= IMBALANCE_THRESHOLD else "  → imbalanced-learn not installed, skipped")

    # Save
    out = OUT_DIR / name
    out.mkdir(exist_ok=True)
    joblib.dump(X_tr_tfidf,  out / "X_train.pkl")
    joblib.dump(X_val_tfidf, out / "X_val.pkl")
    joblib.dump(X_te_tfidf,  out / "X_test.pkl")
    joblib.dump(y_tr,         out / "y_train.pkl")
    joblib.dump(y_val,        out / "y_val.pkl")
    joblib.dump(y_te,         out / "y_test.pkl")
    joblib.dump(tfidf,        out / "tfidf.pkl")
    joblib.dump(le,           out / "label_encoder.pkl")

    meta = {
        "dataset"       : name,
        "source_file"   : path.name,
        "total_rows"    : int(len(df)),
        "train_rows"    : int(X_tr_tfidf.shape[0]),
        "val_rows"      : int(len(X_val)),
        "test_rows"     : int(len(X_te)),
        "tfidf_features": int(X_tr_tfidf.shape[1]),
        "smote_applied" : smote_applied,
        "imbalance_ratio": round(ir, 2),
        "categories"    : list(le.classes_),
        "prep_time_s"   : round(time.time() - t0, 1),
    }
    with open(out / "meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    print(f"  Saved to: tests/prepared/{name}/")
    print(f"  Time    : {meta['prep_time_s']}s")
    return meta


if __name__ == "__main__":
    all_meta = {}
    for name, path in DATASETS.items():
        all_meta[name] = prepare(name, path)

    print("\n" + "="*60)
    print("PREPARATION SUMMARY")
    print("="*60)
    print(f"{'Dataset':<8} {'Rows':>8} {'Train':>8} {'Val':>7} {'Test':>7} {'SMOTE':<7} {'Imb':>5}")
    print("-"*60)
    for name, m in all_meta.items():
        print(f"{name:<8} {m['total_rows']:>8,} {m['train_rows']:>8,} "
              f"{m['val_rows']:>7,} {m['test_rows']:>7,} "
              f"{'yes' if m['smote_applied'] else 'no':<7} {m['imbalance_ratio']:>5.1f}x")
    print("="*60)
    print("Done. Run: python tests/02_train_models.py")
