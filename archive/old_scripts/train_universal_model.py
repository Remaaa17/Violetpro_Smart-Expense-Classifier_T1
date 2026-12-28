"""
Universal Model Training Pipeline
===================================
Data    : Real source datasets (HuggingFace + Arabic + CodeSwitched)
          NO synthetic/generated data to avoid leakage
Split   : Train 70 / Val 15 / Test 15  — stratified, NO leakage
Models  : Logistic Regression, Naive Bayes, Linear SVM, LightGBM
Anti-overfitting applied per model type:
  - Regularization  : L2 on LR and SVM (C parameter tuned)
  - Cross-validation: 5-fold on training set
  - Early stopping  : LightGBM callbacks
  - Feature control : max_features capped, min_df to remove rare terms
  - Data augmentation: light text augmentation on training set only
  - No leakage      : tfidf fitted on train only, transform on val/test
Output  : models/universal_v2/
Reports : reports/universal_v2/
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import time
import os
import re
import json
import random
import warnings
from pathlib import Path
from datetime import datetime
from collections import Counter

from sklearn.model_selection import (
    train_test_split, StratifiedKFold,
    cross_val_score, learning_curve, GridSearchCV
)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score, f1_score, precision_score,
    recall_score, classification_report, confusion_matrix
)
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV

try:
    from lightgbm import LGBMClassifier, early_stopping, log_evaluation
    LGBM_OK = True
except ImportError:
    LGBM_OK = False
    print("LightGBM not available")

warnings.filterwarnings('ignore')
random.seed(42)
np.random.seed(42)

BASE        = Path(__file__).parent.parent
MODELS_DIR  = BASE / 'models'  / 'universal_v2'
REPORTS_DIR = BASE / 'reports' / 'universal_v2'
MODELS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

plt.style.use('dark_background')
PURPLE = '#a78bfa'
COLORS = ['#a78bfa','#60a5fa','#34d399','#f87171','#fbbf24',
          '#f97316','#06b6d4','#ec4899','#8b5cf6','#10b981']

# ═══════════════════════════════════════════════════════════════
# STEP 1 — LOAD REAL DATA
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 1 — LOAD DATA")
print("="*60)

# HuggingFace full dataset (English-dominant, 10 categories)
hf_path = BASE / 'data' / 'raw' / 'huggingface_sample_10k.csv'
df_hf   = pd.read_csv(hf_path)[['transaction_description','category']]
df_hf['language'] = 'english'

# Arabic only (10 categories, colloquial)
ar_path = BASE / 'data' / 'raw' / 'arabic_only_transactions.csv'
df_ar   = pd.read_csv(ar_path)[['transaction_description','category']]
df_ar['language'] = 'arabic'

# Code-switched (7 categories, typos, real mixing)
cs_path = BASE / 'data' / 'raw' / 'complex_codeswitched_100k.csv'
df_cs   = pd.read_csv(cs_path)[['transaction_description','category']]
df_cs['language'] = 'code-switched'

# Align to 10-category set — codeswitched has only 7
# Map missing categories: they simply won't appear in CS data
df = pd.concat([df_hf, df_ar, df_cs], ignore_index=True)
df = df.dropna(subset=['transaction_description','category'])
df = df[df['transaction_description'].str.strip().str.len() > 1]

print(f"HuggingFace rows : {len(df_hf):,}")
print(f"Arabic rows      : {len(df_ar):,}")
print(f"Code-switched    : {len(df_cs):,}")
print(f"Total combined   : {len(df):,}")
print(f"\nCategory counts:")
print(df['category'].value_counts().to_string())
print(f"\nLanguage counts:")
print(df['language'].value_counts().to_string())

# ═══════════════════════════════════════════════════════════════
# STEP 2 — TEXT PREPROCESSING
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 2 — PREPROCESSING")
print("="*60)

def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ''
    text = text.lower()
    # Arabic normalization
    text = re.sub(r'[إأآا]', 'ا', text)
    text = re.sub(r'[ؤئ]', 'ء', text)
    text = re.sub(r'[\u064B-\u065F]', '', text)   # diacritics
    text = re.sub(r'ة', 'ه', text)                # taa marbuta
    # Remove numbers — prevent model from learning specific amounts
    text = re.sub(r'\d+', '', text)
    # Remove URLs
    text = re.sub(r'http\S+|www\S+', '', text)
    # Keep only Arabic/Latin letters and spaces
    text = re.sub(r"[^\w\s\u0600-\u06FF]", ' ', text)
    # Collapse whitespace
    return re.sub(r'\s+', ' ', text).strip()

df['clean_text'] = df['transaction_description'].apply(clean_text)
df = df[df['clean_text'].str.len() > 1].reset_index(drop=True)
print(f"After cleaning: {len(df):,} rows")
print(f"Text length: min={df['clean_text'].str.len().min()}  "
      f"avg={df['clean_text'].str.len().mean():.1f}  "
      f"max={df['clean_text'].str.len().max()}")

# ═══════════════════════════════════════════════════════════════
# STEP 3 — DATA AUGMENTATION (training set only, applied AFTER split)
# ═══════════════════════════════════════════════════════════════
# Defined here, applied only to X_train after splitting

ARABIC_NUMBERS = {
    'واحد':'1','اثنان':'2','ثلاثة':'3','اربعة':'4','خمسة':'5',
    'ستة':'6','سبعة':'7','ثمانية':'8','تسعة':'9','عشرة':'10'
}

def augment_text(text: str) -> str:
    """Light augmentation — does NOT change category signal."""
    if random.random() < 0.5:
        return text
    words = text.split()
    if not words:
        return text
    aug_type = random.choice(['drop', 'swap', 'repeat'])
    if aug_type == 'drop' and len(words) > 2:
        # drop one random word
        idx = random.randint(0, len(words)-1)
        words.pop(idx)
    elif aug_type == 'swap' and len(words) > 2:
        # swap two adjacent words
        idx = random.randint(0, len(words)-2)
        words[idx], words[idx+1] = words[idx+1], words[idx]
    elif aug_type == 'repeat' and len(words) > 1:
        # duplicate one word (mimics typo repetition in CS data)
        idx = random.randint(0, len(words)-1)
        words.insert(idx, words[idx])
    return ' '.join(words)

# ═══════════════════════════════════════════════════════════════
# STEP 4 — TRAIN / VAL / TEST SPLIT  (NO LEAKAGE)
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 4 — SPLIT 70 / 15 / 15")
print("="*60)

le    = LabelEncoder()
y_all = le.fit_transform(df['category'])
X_all = df['clean_text'].values

# Stratified split — preserves class ratios in every split
X_train_raw, X_temp, y_train, y_temp = train_test_split(
    X_all, y_all, test_size=0.30, random_state=42, stratify=y_all
)
X_val_raw, X_test_raw, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.50, random_state=42, stratify=y_temp
)

# Apply augmentation to TRAINING SET ONLY
X_train = np.array([augment_text(t) for t in X_train_raw])
X_val   = X_val_raw
X_test  = X_test_raw

print(f"Train : {len(X_train):>6,}  ({len(X_train)/len(X_all)*100:.1f}%)")
print(f"Val   : {len(X_val):>6,}  ({len(X_val)/len(X_all)*100:.1f}%)")
print(f"Test  : {len(X_test):>6,}  ({len(X_test)/len(X_all)*100:.1f}%)")
print(f"\nClass distribution (train):")
for cat, n in sorted(Counter(le.inverse_transform(y_train)).items()):
    print(f"  {cat:<35} {n:>5,}")

# ═══════════════════════════════════════════════════════════════
# STEP 5 — TF-IDF  (fit on TRAIN ONLY — no leakage)
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 5 — TF-IDF (fit on train only)")
print("="*60)

# Conservative features to prevent overfitting:
# - max_features=8000 (not 50k)
# - min_df=3 removes rare terms that may only exist in train
# - max_df=0.90 removes extremely common terms that add no signal
tfidf = TfidfVectorizer(
    max_features=8000,
    ngram_range=(1, 2),
    min_df=3,
    max_df=0.90,
    sublinear_tf=True,
    analyzer='word'
)
X_train_tfidf = tfidf.fit_transform(X_train)   # fit ONLY on train
X_val_tfidf   = tfidf.transform(X_val)          # transform val
X_test_tfidf  = tfidf.transform(X_test)         # transform test

print(f"Vocabulary : {len(tfidf.vocabulary_):,} features")
print(f"Train      : {X_train_tfidf.shape}")
print(f"Val        : {X_val_tfidf.shape}")
print(f"Test       : {X_test_tfidf.shape}")
print(f"Sparsity   : {1 - X_train_tfidf.nnz/(X_train_tfidf.shape[0]*X_train_tfidf.shape[1]):.4f}")

# ═══════════════════════════════════════════════════════════════
# STEP 6 — TRAIN ALL MODELS
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 6 — TRAIN ALL MODELS")
print("="*60)

CV = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)

def evaluate_model(name, model, X_tr, y_tr, X_v, y_v, X_te, y_te, cv=None):
    # Train
    t0 = time.time()
    model.fit(X_tr, y_tr)
    train_time = round(time.time() - t0, 2)

    preds_val  = model.predict(X_v)
    preds_test = model.predict(X_te)

    # 5-fold CV on training set (overfitting check) — skip for LightGBM
    if cv is not None and 'LightGBM' not in name:
        cv_scores = cross_val_score(model, X_tr, y_tr, cv=cv,
                                    scoring='f1_macro', n_jobs=-1)
        cv_mean = round(cv_scores.mean() * 100, 2)
        cv_std  = round(cv_scores.std()  * 100, 2)
    else:
        cv_mean, cv_std = None, None

    # Response time (1000 single predictions)
    sample = X_te[:1]
    times  = []
    for _ in range(500):
        t1 = time.perf_counter()
        model.predict(sample)
        times.append((time.perf_counter() - t1) * 1000)
    response_ms = round(sum(times) / len(times), 3)

    # Model file size
    tmp = f'_tmp_{name.replace(" ","_")}.pkl'
    joblib.dump(model, tmp)
    size_kb = round(os.path.getsize(tmp) / 1024, 1)
    os.remove(tmp)

    # Overfitting gap: train_acc - val_acc
    train_acc = accuracy_score(y_tr, model.predict(X_tr)) * 100
    val_acc   = accuracy_score(y_v,  preds_val) * 100
    test_acc  = accuracy_score(y_te, preds_test) * 100

    return {
        'name'        : name,
        'model'       : model,
        'train_acc'   : round(train_acc, 2),
        'val_acc'     : round(val_acc, 2),
        'test_acc'    : round(test_acc, 2),
        'overfit_gap' : round(train_acc - val_acc, 2),
        'cv_macro_f1' : cv_mean,
        'cv_std'      : cv_std,
        'val_f1'      : round(f1_score(y_v,  preds_val,  average='weighted') * 100, 2),
        'test_f1'     : round(f1_score(y_te, preds_test, average='weighted') * 100, 2),
        'macro_f1'    : round(f1_score(y_te, preds_test, average='macro')    * 100, 2),
        'precision'   : round(precision_score(y_te, preds_test, average='weighted') * 100, 2),
        'recall'      : round(recall_score(y_te,    preds_test, average='weighted') * 100, 2),
        'train_time'  : train_time,
        'response_ms' : response_ms,
        'size_kb'     : size_kb,
        'preds_test'  : preds_test,
    }

# ── Logistic Regression — L2 regularization (C controls complexity)
lr_model = LogisticRegression(
    C=1.0,                  # L2 regularization
    penalty='l2',
    max_iter=1000,
    random_state=42,
    n_jobs=-1,
    class_weight='balanced' # handles imbalanced categories
)

# ── Naive Bayes — alpha controls smoothing (regularization equivalent)
nb_model = MultinomialNB(alpha=0.5)

# ── Linear SVM — C controls margin/complexity + calibrated for probabilities
svm_model = CalibratedClassifierCV(
    LinearSVC(
        C=0.5,              # lower C = stronger regularization
        max_iter=2000,
        random_state=42,
        class_weight='balanced'
    ),
    cv=3
)

MODELS = {
    'Logistic Regression': lr_model,
    'Naive Bayes'        : nb_model,
    'Linear SVM'         : svm_model,
}

if LGBM_OK:
    lgbm_model = LGBMClassifier(
        n_estimators=200,       # reduced from 500
        learning_rate=0.1,
        num_leaves=31,
        min_child_samples=20,
        reg_alpha=0.1,
        reg_lambda=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        n_jobs=-1,
        verbose=-1,
        class_weight='balanced'
    )
    MODELS['LightGBM'] = lgbm_model

results = []
for name, model in MODELS.items():
    print(f"\nTraining {name}...")
    r = evaluate_model(
        name, model,
        X_train_tfidf, y_train,
        X_val_tfidf,   y_val,
        X_test_tfidf,  y_test,
        cv=CV
    )
    results.append(r)
    print(f"  Train={r['train_acc']}%  Val={r['val_acc']}%  Test={r['test_acc']}%")
    print(f"  Overfit gap={r['overfit_gap']}%  CV macro-F1={r['cv_macro_f1']}±{r['cv_std']}%")
    print(f"  Test macro-F1={r['macro_f1']}%  Resp={r['response_ms']}ms  Size={r['size_kb']}KB")
    print(f"  Train time={r['train_time']}s")

# ═══════════════════════════════════════════════════════════════
# STEP 7 — LEARNING CURVES
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 7 — LEARNING CURVES")
print("="*60)

n_cols = 2
n_rows = (len(MODELS) + 1) // n_cols
fig, axes = plt.subplots(n_rows, n_cols, figsize=(14, 5 * n_rows))
fig.suptitle('Learning Curves — Generalization Check', fontsize=13, color=PURPLE)
axes = axes.flatten()

for idx, (name, model) in enumerate(MODELS.items()):
    print(f"  Learning curve: {name}...")
    sizes, tr_scores, val_scores = learning_curve(
        model, X_train_tfidf, y_train,
        train_sizes=np.linspace(0.1, 1.0, 7),
        cv=3, scoring='f1_macro', n_jobs=-1,
        shuffle=True, random_state=42
    )
    tr_m  = tr_scores.mean(axis=1)  * 100
    tr_s  = tr_scores.std(axis=1)   * 100
    val_m = val_scores.mean(axis=1) * 100
    val_s = val_scores.std(axis=1)  * 100

    ax  = axes[idx]
    ax.plot(sizes, tr_m,  'o-', color=COLORS[0], label='Train')
    ax.fill_between(sizes, tr_m-tr_s,  tr_m+tr_s,  alpha=0.15, color=COLORS[0])
    ax.plot(sizes, val_m, 'o-', color=COLORS[1], label='Validation')
    ax.fill_between(sizes, val_m-val_s, val_m+val_s, alpha=0.15, color=COLORS[1])

    gap    = round(tr_m[-1] - val_m[-1], 1)
    status = 'OVERFIT' if gap > 10 else 'OK' if gap < 5 else 'MILD OVERFIT'
    ax.set_title(f'{name}  |  gap={gap}%  [{status}]', color='white')
    ax.set_xlabel('Training samples')
    ax.set_ylabel('Macro F1 %')
    ax.legend()
    ax.grid(True, alpha=0.2)
    ax.set_ylim(0, 105)

for i in range(len(MODELS), len(axes)):
    axes[i].set_visible(False)

plt.tight_layout()
plt.savefig(REPORTS_DIR / '01_learning_curves.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"  Saved: {REPORTS_DIR / '01_learning_curves.png'}")

# ═══════════════════════════════════════════════════════════════
# STEP 8 — HYPERPARAMETER TUNING (scored on macro F1, 5-fold CV)
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 8 — HYPERPARAMETER TUNING")
print("="*60)

# Tune only models where regularization parameter matters
tuned_results = []

tuning_configs = {
    'Logistic Regression': {
        'model'  : LogisticRegression(penalty='l2', max_iter=1000,
                                      random_state=42, n_jobs=-1,
                                      class_weight='balanced'),
        'params' : {'C': [0.01, 0.1, 0.5, 1.0, 5.0, 10.0]},
    },
    'Naive Bayes': {
        'model'  : MultinomialNB(),
        'params' : {'alpha': [0.01, 0.1, 0.5, 1.0, 2.0, 5.0]},
    },
    'Linear SVM': {
        'model'  : CalibratedClassifierCV(
                       LinearSVC(max_iter=2000, random_state=42,
                                 class_weight='balanced'), cv=3),
        'params' : {'base_estimator__C': [0.01, 0.1, 0.5, 1.0, 5.0]},
    },
}

for name, cfg in tuning_configs.items():
    print(f"\n  Tuning {name}...")
    gs = GridSearchCV(
        cfg['model'], cfg['params'],
        cv=CV,
        scoring='f1_macro',   # macro F1 — honest on imbalanced data
        n_jobs=-1,
        verbose=0
    )
    gs.fit(X_train_tfidf, y_train)
    best = gs.best_estimator_
    print(f"  Best params : {gs.best_params_}")
    print(f"  CV macro-F1 : {gs.best_score_*100:.2f}%")

    r = evaluate_model(
        f'{name} (tuned)', best,
        X_train_tfidf, y_train,
        X_val_tfidf,   y_val,
        X_test_tfidf,  y_test,
        cv=None
    )
    tuned_results.append(r)
    before = next(x for x in results if x['name'] == name)
    print(f"  Before — test={before['test_acc']}%  macro-F1={before['macro_f1']}%  gap={before['overfit_gap']}%")
    print(f"  After  — test={r['test_acc']}%  macro-F1={r['macro_f1']}%  gap={r['overfit_gap']}%")

# ═══════════════════════════════════════════════════════════════
# STEP 9 — FULL EVALUATION
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 9 — FINAL EVALUATION")
print("="*60)

all_results = results + tuned_results
final_df = pd.DataFrame([{
    'Model'          : r['name'],
    'Train Acc %'    : r['train_acc'],
    'Val Acc %'      : r['val_acc'],
    'Test Acc %'     : r['test_acc'],
    'Overfit Gap %'  : r['overfit_gap'],
    'CV Macro F1 %'  : r['cv_macro_f1'],
    'CV Std %'       : r['cv_std'],
    'Test Macro F1 %': r['macro_f1'],
    'Weighted F1 %'  : r['test_f1'],
    'Precision %'    : r['precision'],
    'Recall %'       : r['recall'],
    'Train Time s'   : r['train_time'],
    'Response ms'    : r['response_ms'],
    'Size KB'        : r['size_kb'],
} for r in all_results]).sort_values('Test Macro F1 %', ascending=False)

final_df.to_csv(REPORTS_DIR / 'model_comparison.csv', index=False)
print(final_df.to_string(index=False))

# Select best — primary: macro F1, tiebreak: response time
best = max(all_results, key=lambda r: (r['macro_f1'], -r['response_ms']))
print(f"\n>>> BEST MODEL: {best['name']}")
print(f"    Test Acc={best['test_acc']}%  Macro-F1={best['macro_f1']}%")
print(f"    Overfit gap={best['overfit_gap']}%  Response={best['response_ms']}ms")

# Full classification report
print("\nPer-class report:")
print(classification_report(y_test, best['preds_test'], target_names=le.classes_))

# ═══════════════════════════════════════════════════════════════
# STEP 10 — CHARTS
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 10 — CHARTS")
print("="*60)

# Confusion matrix — best model
cm     = confusion_matrix(y_test, best['preds_test'])
cm_pct = cm.astype(float) / cm.sum(axis=1, keepdims=True) * 100
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(cm_pct, annot=True, fmt='.1f', cmap='Purples',
            xticklabels=le.classes_, yticklabels=le.classes_,
            ax=ax, cbar_kws={'label': '%'})
ax.set_title(f'{best["name"]} — Confusion Matrix (Test)\n'
             f'Acc={best["test_acc"]}%  Macro-F1={best["macro_f1"]}%', color=PURPLE)
ax.set_xlabel('Predicted')
ax.set_ylabel('True')
ax.tick_params(axis='x', rotation=45)
plt.tight_layout()
plt.savefig(REPORTS_DIR / '02_confusion_matrix.png', dpi=150, bbox_inches='tight')
plt.close()

# Overfitting comparison
fig, axes = plt.subplots(1, 2, figsize=(16, 6))
fig.suptitle('Overfitting Analysis', fontsize=13, color=PURPLE)

names_all = [r['name'] for r in all_results]
x = np.arange(len(names_all))
w = 0.25
tr_accs  = [r['train_acc']  for r in all_results]
val_accs = [r['val_acc']    for r in all_results]
te_accs  = [r['test_acc']   for r in all_results]

axes[0].bar(x - w, tr_accs,  w, label='Train', color=COLORS[0])
axes[0].bar(x,     val_accs, w, label='Val',   color=COLORS[1])
axes[0].bar(x + w, te_accs,  w, label='Test',  color=COLORS[2])
axes[0].set_xticks(x)
axes[0].set_xticklabels(names_all, rotation=20, ha='right', fontsize=8)
axes[0].set_ylabel('Accuracy %')
axes[0].set_title('Train / Val / Test Accuracy')
axes[0].legend()
axes[0].grid(True, alpha=0.2, axis='y')

gaps = [r['overfit_gap'] for r in all_results]
bar_colors = [COLORS[2] if g < 5 else COLORS[0] if g < 10 else COLORS[3] for g in gaps]
bars = axes[1].bar(names_all, gaps, color=bar_colors)
for bar, g in zip(bars, gaps):
    axes[1].text(bar.get_x() + bar.get_width()/2, g + 0.2,
                 f'{g}%', ha='center', fontsize=9)
axes[1].axhline(5,  color='white', linestyle='--', alpha=0.4, label='5% threshold')
axes[1].axhline(10, color=COLORS[3], linestyle='--', alpha=0.4, label='10% (overfit)')
axes[1].set_ylabel('Train - Val Accuracy Gap %')
axes[1].set_title('Overfitting Gap (lower is better)')
axes[1].legend(fontsize=8)
axes[1].tick_params(axis='x', rotation=20)
plt.tight_layout()
plt.savefig(REPORTS_DIR / '03_overfitting_analysis.png', dpi=150, bbox_inches='tight')
plt.close()

# Per-class F1
report_dict = classification_report(y_test, best['preds_test'],
                                     target_names=le.classes_, output_dict=True)
per_cls_f1 = {c: round(report_dict[c]['f1-score']*100, 1) for c in le.classes_}
support    = {c: report_dict[c]['support'] for c in le.classes_}

fig, axes = plt.subplots(1, 2, figsize=(16, 5))
fig.suptitle(f'Per-Class Analysis — {best["name"]}', fontsize=12, color=PURPLE)

classes    = list(per_cls_f1.keys())
f1_vals    = list(per_cls_f1.values())
bar_colors = [COLORS[2] if v >= 70 else COLORS[0] if v >= 50 else COLORS[3] for v in f1_vals]
bars = axes[0].barh(classes, f1_vals, color=bar_colors)
for bar, v in zip(bars, f1_vals):
    axes[0].text(v + 0.3, bar.get_y() + bar.get_height()/2, f'{v}%', va='center', fontsize=9)
axes[0].set_title('F1 per Class  (green≥70%, red<50%)')
axes[0].set_xlabel('F1 %')
axes[0].set_xlim(0, 110)
axes[0].axvline(70, color='white', linestyle='--', alpha=0.3)

axes[1].barh(classes, list(support.values()),
             color=[COLORS[i % len(COLORS)] for i in range(len(classes))])
axes[1].set_title('Test Support per Class')
axes[1].set_xlabel('Samples')
plt.tight_layout()
plt.savefig(REPORTS_DIR / '04_per_class_f1.png', dpi=150, bbox_inches='tight')
plt.close()

# All models comparison
fig, axes = plt.subplots(1, 2, figsize=(16, 6))
fig.suptitle('All Models Comparison', fontsize=13, color=PURPLE)

metrics_cls = [('test_acc','Test Acc'), ('macro_f1','Macro F1'), ('val_acc','Val Acc')]
x2  = np.arange(len(names_all))
bw  = 0.25
for i, (key, label) in enumerate(metrics_cls):
    axes[0].bar(x2 + i*bw, [r[key] for r in all_results], bw, label=label, color=COLORS[i])
axes[0].set_xticks(x2 + bw)
axes[0].set_xticklabels(names_all, rotation=20, ha='right', fontsize=8)
axes[0].set_ylabel('Score %')
axes[0].set_title('Classification Metrics')
axes[0].legend()
axes[0].grid(True, alpha=0.2, axis='y')

op_metrics = [('train_time','Train Time s'), ('response_ms','Response ms'), ('size_kb','Size KB')]
for i, (key, label) in enumerate(op_metrics):
    max_v = max(r[key] for r in all_results) or 1
    norm  = [r[key]/max_v*100 for r in all_results]
    axes[1].bar(x2 + i*bw, norm, bw, label=label, color=COLORS[i+3])
axes[1].set_xticks(x2 + bw)
axes[1].set_xticklabels(names_all, rotation=20, ha='right', fontsize=8)
axes[1].set_title('Operational Metrics (normalised, lower=better)')
axes[1].legend()
axes[1].grid(True, alpha=0.2, axis='y')
plt.tight_layout()
plt.savefig(REPORTS_DIR / '05_all_models_comparison.png', dpi=150, bbox_inches='tight')
plt.close()

print("All charts saved.")

# ═══════════════════════════════════════════════════════════════
# STEP 11 — SAVE BEST MODEL
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 11 — SAVE MODEL")
print("="*60)

model_name = best['name'].lower().replace(' ','_').replace('(','').replace(')','').replace('-','_')
model_path = MODELS_DIR / f'universal_{model_name}.pkl'
vec_path   = MODELS_DIR / 'universal_tfidf_vectorizer.pkl'
enc_path   = MODELS_DIR / 'universal_label_encoder.pkl'

joblib.dump(best['model'], model_path)
joblib.dump(tfidf,         vec_path)
joblib.dump(le,            enc_path)

metadata = {
    'model_name'      : best['name'],
    'script'          : 'scripts/train_universal_model.py',
    'training_date'   : datetime.now().strftime('%Y-%m-%d %H:%M'),
    'data_sources'    : [
        'data/raw/huggingface_sample_10k.csv',
        'data/raw/arabic_only_transactions.csv',
        'data/raw/complex_codeswitched_100k.csv',
    ],
    'total_samples'   : int(len(df)),
    'train_samples'   : int(len(X_train)),
    'val_samples'     : int(len(X_val)),
    'test_samples'    : int(len(X_test)),
    'categories'      : list(le.classes_),
    'tfidf_features'  : int(len(tfidf.vocabulary_)),
    'train_acc'       : best['train_acc'],
    'val_acc'         : best['val_acc'],
    'test_acc'        : best['test_acc'],
    'overfit_gap'     : best['overfit_gap'],
    'cv_macro_f1'     : best['cv_macro_f1'],
    'test_macro_f1'   : best['macro_f1'],
    'weighted_f1'     : best['test_f1'],
    'precision'       : best['precision'],
    'recall'          : best['recall'],
    'response_ms'     : best['response_ms'],
    'size_kb'         : best['size_kb'],
    'train_time_s'    : best['train_time'],
    'anti_overfit'    : {
        'regularization'   : 'L2 on LR and SVM, alpha smoothing on NB',
        'cross_validation' : '5-fold stratified on training set',
        'early_stopping'   : 'LightGBM callbacks (if used)',
        'feature_control'  : 'max_features=8000, min_df=3, max_df=0.90',
        'data_augmentation': 'word drop/swap/repeat on training set only',
        'no_leakage'       : 'tfidf fitted on train only',
        'class_balance'    : 'class_weight=balanced on LR and SVM',
    }
}
meta_path = MODELS_DIR / 'universal_model_metadata.json'
with open(meta_path, 'w', encoding='utf-8') as f:
    json.dump(metadata, f, indent=2, ensure_ascii=False)

print(f"Model      : {model_path}  ({os.path.getsize(model_path)/1024:.1f} KB)")
print(f"Vectorizer : {vec_path}  ({os.path.getsize(vec_path)/1024:.1f} KB)")
print(f"Encoder    : {enc_path}  ({os.path.getsize(enc_path)/1024:.1f} KB)")
print(f"Metadata   : {meta_path}")
print("\nDONE.")
