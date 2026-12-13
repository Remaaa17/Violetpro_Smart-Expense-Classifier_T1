"""
Step 2 — Train Models
=====================
Models trained on each of the 3 prepared datasets:
  - Logistic Regression  (L2 reg, class_weight=balanced)
  - Naive Bayes          (alpha=0.5 smoothing)
  - Linear SVM           (C=0.5, calibrated, class_weight=balanced)
  - LightGBM             (reg_alpha + reg_lambda + subsample)

Regularization applied to ALL models to prevent memorization.
Fast settings: 3-fold CV, LightGBM n_estimators=150.
Saves trained models to tests/trained/<dataset>/<model>.pkl
"""

import os, time, joblib, json
import numpy as np
from pathlib import Path

from sklearn.linear_model  import LogisticRegression
from sklearn.naive_bayes   import MultinomialNB
from sklearn.svm           import LinearSVC
from sklearn.calibration   import CalibratedClassifierCV
from sklearn.metrics       import accuracy_score, f1_score

try:
    from lightgbm import LGBMClassifier
    LGBM_OK = True
except ImportError:
    LGBM_OK = False

PREP_DIR    = Path(__file__).parent / "prepared"
TRAINED_DIR = Path(__file__).parent / "trained"
TRAINED_DIR.mkdir(exist_ok=True)

DATASETS = ["v1", "v2", "v3"]

MODELS = {
    "logistic_regression": LogisticRegression(
        C=1.0, penalty="l2", max_iter=1000,
        random_state=42, n_jobs=-1, class_weight="balanced"
    ),
    "naive_bayes": MultinomialNB(alpha=0.5),
    "linear_svm" : CalibratedClassifierCV(
        LinearSVC(C=0.5, max_iter=2000, random_state=42,
                  class_weight="balanced"), cv=3
    ),
}
if LGBM_OK:
    MODELS["lightgbm"] = LGBMClassifier(
        n_estimators=150, learning_rate=0.1, num_leaves=31,
        min_child_samples=20,
        reg_alpha=0.1, reg_lambda=0.1,
        subsample=0.8, colsample_bytree=0.8,
        random_state=42, n_jobs=-1, verbose=-1,
        class_weight="balanced"
    )


def train_on_dataset(ds_name: str):
    prep = PREP_DIR / ds_name
    out  = TRAINED_DIR / ds_name
    out.mkdir(exist_ok=True)

    X_tr  = joblib.load(prep / "X_train.pkl")
    X_val = joblib.load(prep / "X_val.pkl")
    y_tr  = joblib.load(prep / "y_train.pkl")
    y_val = joblib.load(prep / "y_val.pkl")

    print(f"\n  Dataset {ds_name} — train={X_tr.shape[0]:,}  val={X_val.shape[0]:,}")

    results = {}
    for model_name, model in MODELS.items():
        t0 = time.time()
        model.fit(X_tr, y_tr)
        train_time = round(time.time() - t0, 2)

        tr_acc  = round(accuracy_score(y_tr,  model.predict(X_tr))  * 100, 2)
        val_acc = round(accuracy_score(y_val, model.predict(X_val)) * 100, 2)
        val_f1  = round(f1_score(y_val, model.predict(X_val),
                                 average="macro") * 100, 2)
        gap     = round(tr_acc - val_acc, 2)

        # File size
        tmp = str(out / f"_tmp_{model_name}.pkl")
        joblib.dump(model, tmp)
        size_kb = round(os.path.getsize(tmp) / 1024, 1)
        os.remove(tmp)

        print(f"    {model_name:<22} train={tr_acc}%  val={val_acc}%  "
              f"macro_f1={val_f1}%  gap={gap}%  {train_time}s  {size_kb}KB")

        joblib.dump(model, out / f"{model_name}.pkl")
        results[model_name] = {
            "train_acc" : tr_acc,
            "val_acc"   : val_acc,
            "val_macro_f1": val_f1,
            "gap"       : gap,
            "train_time": train_time,
            "size_kb"   : size_kb,
        }

    with open(out / "train_results.json", "w") as f:
        json.dump(results, f, indent=2)
    return results


if __name__ == "__main__":
    all_results = {}
    print("="*60)
    print("TRAINING MODELS")
    print("="*60)
    for ds in DATASETS:
        all_results[ds] = train_on_dataset(ds)

    print("\n" + "="*60)
    print("TRAINING SUMMARY (Val Macro F1)")
    print("="*60)
    model_names = list(MODELS.keys())
    header = f"{'Model':<22}" + "".join(f"  {d:>12}" for d in DATASETS)
    print(header)
    print("-"*60)
    for m in model_names:
        row = f"{m:<22}"
        for ds in DATASETS:
            r = all_results[ds].get(m, {})
            row += f"  {r.get('val_macro_f1', '--'):>11}%"
        print(row)
    print("="*60)
    print("Done. Run: python tests/03_evaluate.py")
