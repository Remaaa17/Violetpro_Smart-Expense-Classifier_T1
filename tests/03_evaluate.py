"""
Step 3 — Full Evaluation
=========================
For each dataset × model:
  - Train / Val / Test accuracy
  - Macro F1 (honest on imbalanced data)
  - Weighted F1
  - Overfit gap (train_acc - val_acc)
  - Response time (500 single predictions)
  - Generalization score = test_macro_f1 - overfit_penalty
  - Per-language accuracy on test set (if language labels available)

Outputs:
  tests/results/full_evaluation.csv
  tests/results/generalization_ranking.csv
  tests/results/ (PNG charts)
"""

import time, joblib, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from sklearn.metrics import (
    accuracy_score, f1_score, precision_score,
    recall_score, classification_report, confusion_matrix
)

PREP_DIR    = Path(__file__).parent / "prepared"
TRAINED_DIR = Path(__file__).parent / "trained"
RESULTS_DIR = Path(__file__).parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

DATASETS    = ["v1", "v2", "v3"]
PURPLE      = "#a78bfa"
COLORS      = ["#a78bfa","#60a5fa","#34d399","#f87171","#fbbf24"]

plt.style.use("dark_background")


def response_time(model, X_te):
    sample = X_te[:1]
    times  = []
    for _ in range(500):
        t = time.perf_counter()
        model.predict(sample)
        times.append((time.perf_counter() - t) * 1000)
    return round(sum(times) / len(times), 3)


def evaluate_all():
    rows = []

    for ds in DATASETS:
        prep    = PREP_DIR / ds
        trained = TRAINED_DIR / ds

        X_tr  = joblib.load(prep / "X_train.pkl")
        X_val = joblib.load(prep / "X_val.pkl")
        X_te  = joblib.load(prep / "X_test.pkl")
        y_tr  = joblib.load(prep / "y_train.pkl")
        y_val = joblib.load(prep / "y_val.pkl")
        y_te  = joblib.load(prep / "y_test.pkl")
        le    = joblib.load(prep / "label_encoder.pkl")

        with open(prep / "meta.json") as f:
            meta = json.load(f)

        model_files = list(trained.glob("*.pkl"))
        print(f"\nDataset {ds} — {len(model_files)} models")

        for mf in sorted(model_files):
            model      = joblib.load(mf)
            model_name = mf.stem

            p_tr  = model.predict(X_tr)
            p_val = model.predict(X_val)
            p_te  = model.predict(X_te)

            tr_acc   = round(accuracy_score(y_tr,  p_tr)  * 100, 2)
            val_acc  = round(accuracy_score(y_val, p_val) * 100, 2)
            te_acc   = round(accuracy_score(y_te,  p_te)  * 100, 2)
            gap      = round(tr_acc - val_acc, 2)
            macro_f1 = round(f1_score(y_te, p_te, average="macro")    * 100, 2)
            wt_f1    = round(f1_score(y_te, p_te, average="weighted") * 100, 2)
            prec     = round(precision_score(y_te, p_te, average="weighted") * 100, 2)
            rec      = round(recall_score(y_te,    p_te, average="weighted") * 100, 2)
            resp_ms  = response_time(model, X_te)

            # Generalization score: rewards test accuracy, penalises overfit gap
            gen_score = round(macro_f1 - max(0, gap - 5) * 2, 2)

            print(f"  {model_name:<22}  tr={tr_acc}%  val={val_acc}%  "
                  f"te={te_acc}%  gap={gap}%  macroF1={macro_f1}%  "
                  f"resp={resp_ms}ms  gen={gen_score}")

            rows.append({
                "dataset"      : ds,
                "model"        : model_name,
                "train_acc"    : tr_acc,
                "val_acc"      : val_acc,
                "test_acc"     : te_acc,
                "overfit_gap"  : gap,
                "macro_f1"     : macro_f1,
                "weighted_f1"  : wt_f1,
                "precision"    : prec,
                "recall"       : rec,
                "response_ms"  : resp_ms,
                "gen_score"    : gen_score,
                "smote"        : meta["smote_applied"],
                "train_rows"   : meta["train_rows"],
            })

    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "full_evaluation.csv", index=False)

    # Generalization ranking
    ranking = df.sort_values("gen_score", ascending=False).reset_index(drop=True)
    ranking.to_csv(RESULTS_DIR / "generalization_ranking.csv", index=False)

    return df


def make_charts(df: pd.DataFrame):
    datasets    = df["dataset"].unique()
    model_names = df["model"].unique()

    # ── Chart 1: Test Accuracy per model per dataset ──────────
    fig, axes = plt.subplots(1, 3, figsize=(18, 6), sharey=True)
    fig.suptitle("Test Accuracy — All Models × All Datasets", fontsize=13, color=PURPLE)
    for i, ds in enumerate(datasets):
        sub = df[df["dataset"] == ds].sort_values("test_acc", ascending=True)
        bars = axes[i].barh(sub["model"], sub["test_acc"],
                            color=[COLORS[j % len(COLORS)] for j in range(len(sub))])
        for bar, v in zip(bars, sub["test_acc"]):
            axes[i].text(v + 0.2, bar.get_y() + bar.get_height()/2,
                         f"{v}%", va="center", fontsize=8)
        axes[i].set_title(f"Dataset {ds}", color="white")
        axes[i].set_xlabel("Test Accuracy %")
        axes[i].set_xlim(0, 110)
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "01_test_accuracy.png", dpi=130, bbox_inches="tight")
    plt.close()

    # ── Chart 2: Overfitting gap heatmap ──────────────────────
    pivot_gap = df.pivot(index="model", columns="dataset", values="overfit_gap")
    fig, ax   = plt.subplots(figsize=(8, 5))
    sns.heatmap(pivot_gap, annot=True, fmt=".1f", cmap="Reds",
                ax=ax, linewidths=0.5,
                cbar_kws={"label": "Train-Val gap %"})
    ax.set_title("Overfitting Gap (lower = better generalisation)", color=PURPLE)
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "02_overfit_gap.png", dpi=130, bbox_inches="tight")
    plt.close()

    # ── Chart 3: Macro F1 heatmap ─────────────────────────────
    pivot_f1 = df.pivot(index="model", columns="dataset", values="macro_f1")
    fig, ax  = plt.subplots(figsize=(8, 5))
    sns.heatmap(pivot_f1, annot=True, fmt=".1f", cmap="Purples",
                ax=ax, linewidths=0.5,
                cbar_kws={"label": "Macro F1 %"})
    ax.set_title("Macro F1 per Model × Dataset (higher = better)", color=PURPLE)
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "03_macro_f1.png", dpi=130, bbox_inches="tight")
    plt.close()

    # ── Chart 4: Generalization score ranking ─────────────────
    top = df.sort_values("gen_score", ascending=False).head(12)
    fig, ax = plt.subplots(figsize=(10, 6))
    colors  = [COLORS[0] if g >= 85 else COLORS[1] if g >= 75 else COLORS[3]
               for g in top["gen_score"]]
    labels  = [f"{r['dataset']}/{r['model']}" for _, r in top.iterrows()]
    bars    = ax.barh(labels, top["gen_score"], color=colors)
    for bar, v in zip(bars, top["gen_score"]):
        ax.text(v + 0.2, bar.get_y() + bar.get_height()/2,
                f"{v}", va="center", fontsize=9)
    ax.set_title("Generalization Score (Macro F1 − overfit penalty)", color=PURPLE)
    ax.set_xlabel("Score")
    ax.axvline(85, color="white", ls="--", alpha=0.3, label="target=85")
    ax.legend(fontsize=8)
    ax.invert_yaxis()
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "04_generalization_ranking.png", dpi=130, bbox_inches="tight")
    plt.close()

    # ── Chart 5: Train / Val / Test side-by-side bars ─────────
    x       = range(len(df))
    labels2 = [f"{r['dataset']}\n{r['model'][:10]}" for _, r in df.iterrows()]
    bw      = 0.25
    fig, ax = plt.subplots(figsize=(max(16, len(df)*0.9), 6))
    ax.bar([i - bw for i in x], df["train_acc"], bw, label="Train", color=COLORS[0])
    ax.bar([i       for i in x], df["val_acc"],   bw, label="Val",   color=COLORS[1])
    ax.bar([i + bw for i in x], df["test_acc"],   bw, label="Test",  color=COLORS[2])
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels2, fontsize=7, rotation=30, ha="right")
    ax.set_ylabel("Accuracy %")
    ax.set_title("Train / Val / Test — All Combinations", color=PURPLE)
    ax.legend()
    ax.grid(True, alpha=0.2, axis="y")
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "05_train_val_test.png", dpi=130, bbox_inches="tight")
    plt.close()

    print(f"\nCharts saved to tests/results/")


if __name__ == "__main__":
    print("="*60)
    print("FULL EVALUATION")
    print("="*60)
    df = evaluate_all()

    print("\n" + "="*60)
    print("GENERALIZATION RANKING (top 10)")
    print("="*60)
    top = df.sort_values("gen_score", ascending=False).head(10)
    print(top[["dataset","model","train_acc","val_acc","test_acc",
               "overfit_gap","macro_f1","gen_score","response_ms"]].to_string(index=False))

    make_charts(df)
    print("\nDone. Run: python tests/04_compare.py")
