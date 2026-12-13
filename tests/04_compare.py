"""
Step 4 — Final Comparison & Winner Selection
=============================================
Reads full_evaluation.csv and produces:
  - Best model per dataset
  - Overall winner (best generalisation across all 3 datasets)
  - Per-language accuracy breakdown
  - Confusion matrix for the overall winner
  - Markdown report: tests/results/COMPARISON_REPORT.md
"""

import joblib, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from sklearn.metrics import classification_report, confusion_matrix

PREP_DIR    = Path(__file__).parent / "prepared"
TRAINED_DIR = Path(__file__).parent / "trained"
RESULTS_DIR = Path(__file__).parent / "results"
DATASETS    = ["v1", "v2", "v3"]
PURPLE      = "#a78bfa"
COLORS      = ["#a78bfa","#60a5fa","#34d399","#f87171","#fbbf24"]

plt.style.use("dark_background")


def load_eval():
    return pd.read_csv(RESULTS_DIR / "full_evaluation.csv")


def best_per_dataset(df: pd.DataFrame):
    print("\n" + "="*60)
    print("BEST MODEL PER DATASET")
    print("="*60)
    bests = {}
    for ds in DATASETS:
        sub  = df[df["dataset"] == ds].sort_values("gen_score", ascending=False)
        best = sub.iloc[0]
        bests[ds] = best
        print(f"\n  Dataset {ds}: {best['model']}")
        print(f"    Train={best['train_acc']}%  Val={best['val_acc']}%  "
              f"Test={best['test_acc']}%  Gap={best['overfit_gap']}%")
        print(f"    Macro F1={best['macro_f1']}%  Gen score={best['gen_score']}")
        print(f"    Response={best['response_ms']} ms")
    return bests


def overall_winner(df: pd.DataFrame):
    # Average generalization score across datasets for each model
    avg = (df.groupby("model")["gen_score"]
             .mean()
             .sort_values(ascending=False)
             .reset_index())
    avg.columns = ["model", "avg_gen_score"]

    print("\n" + "="*60)
    print("OVERALL WINNER (avg gen_score across all 3 datasets)")
    print("="*60)
    print(avg.to_string(index=False))

    winner_name = avg.iloc[0]["model"]
    # Find which dataset+version scored highest for this model
    best_row    = df[df["model"] == winner_name].sort_values("gen_score", ascending=False).iloc[0]
    print(f"\n  >>> WINNER: {winner_name} on dataset {best_row['dataset']}")
    return winner_name, best_row


def per_language_breakdown(winner_name: str, best_row):
    ds   = best_row["dataset"]
    prep = PREP_DIR / ds

    # Load original csv to get language labels
    import pandas as pd_
    src_map = {"v1": "universal_dataset.csv",
               "v2": "universal_dataset_v2.csv",
               "v3": "universal_dataset_v3.csv"}
    import re

    def clean(text):
        if not isinstance(text, str): return ""
        text = text.lower()
        text = re.sub(r"[إأآا]", "ا", text)
        text = re.sub(r"[ؤئ]", "ء", text)
        text = re.sub(r"[\u064B-\u065F]", "", text)
        text = re.sub(r"ة", "ه", text)
        text = re.sub(r"\d+", "", text)
        text = re.sub(r"http\S+|www\S+", "", text)
        text = re.sub(r"[^\w\s\u0600-\u06FF]", " ", text)
        return re.sub(r"\s+", " ", text).strip()

    base  = Path(__file__).parent.parent
    df_   = pd_.read_csv(base / "data" / "raw" / src_map[ds])
    df_["clean"] = df_["transaction_description"].apply(clean)
    df_   = df_[df_["clean"].str.len() > 1].reset_index(drop=True)

    le    = joblib.load(prep / "label_encoder.pkl")
    tfidf = joblib.load(prep / "tfidf.pkl")
    model = joblib.load(TRAINED_DIR / ds / f"{winner_name}.pkl")
    y_all = le.transform(df_["category"])

    from sklearn.model_selection import train_test_split
    _, df_tmp, _, y_tmp = train_test_split(
        df_, y_all, test_size=0.30, random_state=42, stratify=y_all)
    _, df_te, _, y_te = train_test_split(
        df_tmp, y_tmp, test_size=0.50, random_state=42, stratify=y_tmp)

    df_te  = df_te.reset_index(drop=True)
    X_te   = tfidf.transform(df_te["clean"].values)
    preds  = model.predict(X_te)
    df_te["pred"]    = le.inverse_transform(preds)
    df_te["true"]    = df_te["category"]
    df_te["correct"] = df_te["pred"] == df_te["true"]

    if "language" in df_te.columns:
        lang_acc = df_te.groupby("language")["correct"].mean() * 100
        print(f"\n  Per-language accuracy ({winner_name} on {ds}):")
        for lang in lang_acc.index:
            n = df_te[df_te["language"] == lang].shape[0]
            print(f"    {lang:<15}: {lang_acc[lang]:.2f}%  (n={n:,})")

        # Heatmap language × category
        heat = df_te.groupby(["language","true"])["correct"].mean() * 100
        pivot = heat.unstack(level="true")
        fig, ax = plt.subplots(figsize=(14, 4))
        sns.heatmap(pivot, annot=True, fmt=".1f", cmap="Purples",
                    ax=ax, linewidths=0.5, cbar_kws={"label": "Acc %"})
        ax.set_title(f"Accuracy — Language × Category  ({winner_name})", color=PURPLE)
        ax.tick_params(axis="x", rotation=45)
        plt.tight_layout()
        plt.savefig(RESULTS_DIR / "06_per_language.png", dpi=130, bbox_inches="tight")
        plt.close()

    # Confusion matrix
    y_te_arr   = np.array(y_te)
    preds_arr  = np.array(preds)
    cm         = confusion_matrix(y_te_arr, preds_arr)
    cm_pct     = cm.astype(float) / cm.sum(axis=1, keepdims=True) * 100
    fig, ax    = plt.subplots(figsize=(10, 8))
    sns.heatmap(cm_pct, annot=True, fmt=".1f", cmap="Purples",
                xticklabels=le.classes_, yticklabels=le.classes_,
                ax=ax, cbar=False)
    ax.set_title(f"Confusion Matrix — {winner_name} on {ds}", color=PURPLE)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    ax.tick_params(axis="x", rotation=45)
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "07_winner_confusion.png", dpi=130, bbox_inches="tight")
    plt.close()

    print("\n  Per-class report:")
    print(classification_report(y_te_arr, preds_arr, target_names=le.classes_))


def write_report(df: pd.DataFrame, bests: dict, winner_name: str, best_row):
    from datetime import datetime
    now  = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "# Model Comparison Report — 3 Datasets",
        "",
        f"**Generated:** {now}",
        f"**Script:** `tests/04_compare.py`",
        "",
        "---",
        "",
        "## Best Model per Dataset",
        "",
        "| Dataset | Model | Train % | Val % | Test % | Gap % | Macro F1 % | Gen Score | Resp ms |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for ds, r in bests.items():
        lines.append(
            f"| {ds} | {r['model']} | {r['train_acc']} | {r['val_acc']} | "
            f"{r['test_acc']} | {r['overfit_gap']} | {r['macro_f1']} | "
            f"{r['gen_score']} | {r['response_ms']} |"
        )

    lines += [
        "",
        "---",
        "",
        f"## Overall Winner",
        "",
        f"**{winner_name}** on dataset **{best_row['dataset']}**",
        "",
        f"| Metric | Value |",
        f"|---|---|",
        f"| Train Accuracy | {best_row['train_acc']}% |",
        f"| Val Accuracy | {best_row['val_acc']}% |",
        f"| Test Accuracy | {best_row['test_acc']}% |",
        f"| Overfit Gap | {best_row['overfit_gap']}% |",
        f"| Macro F1 | {best_row['macro_f1']}% |",
        f"| Generalization Score | {best_row['gen_score']} |",
        f"| Response Time | {best_row['response_ms']} ms |",
        "",
        "---",
        "",
        "## Full Results",
        "",
        df.sort_values("gen_score", ascending=False).to_markdown(index=False),
        "",
        "---",
        "",
        "## Charts",
        "",
        "| File | Description |",
        "|---|---|",
        "| `01_test_accuracy.png` | Test accuracy per model per dataset |",
        "| `02_overfit_gap.png` | Overfitting gap heatmap |",
        "| `03_macro_f1.png` | Macro F1 heatmap |",
        "| `04_generalization_ranking.png` | Top models by gen score |",
        "| `05_train_val_test.png` | Train/Val/Test all combinations |",
        "| `06_per_language.png` | Winner accuracy by language × category |",
        "| `07_winner_confusion.png` | Winner confusion matrix |",
    ]
    report_path = RESULTS_DIR / "COMPARISON_REPORT.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n  Report saved: {report_path}")


if __name__ == "__main__":
    df      = load_eval()
    bests   = best_per_dataset(df)
    winner_name, best_row = overall_winner(df)
    per_language_breakdown(winner_name, best_row)
    write_report(df, bests, winner_name, best_row)
    print("\n" + "="*60)
    print("DONE — All results in tests/results/")
    print("="*60)
