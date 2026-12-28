"""
Real-World Query Test — 100 realistic conversational queries
=============================================================
Tests the v3 model with:
  - Arabic, English, and mixed-language queries
  - Varying lengths: short (3-5 words), medium (6-12 words), long (13+ words)
  - Natural conversational phrasing (not clean merchant names)
  - Spelling errors, slang, abbreviations

Outputs:
  - Per-language accuracy breakdown
  - Per-length accuracy breakdown
  - Confusion matrix
  - Detailed predictions CSV
  - Performance report
"""

import time, joblib, re
import pandas as pd
import numpy as np
from pathlib import Path
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix, classification_report

TRAINED_DIR = Path(__file__).parent / "trained"
PREP_DIR    = Path(__file__).parent / "prepared"
RESULTS_DIR = Path(__file__).parent / "results"
PURPLE      = "#a78bfa"

plt.style.use("dark_background")


# ========================================================================
# 100 Real-World Queries — Natural conversational style
# ========================================================================

QUERIES = [
    # ── ENGLISH SHORT (10) ───────────────────────────────────────────────
    ("grabbed coffee this morning", "Food & Dining", "english", "short"),
    ("paid my water bill", "Utilities & Services", "english", "short"),
    ("bought groceries today", "Food & Dining", "english", "short"),
    ("doctor checkup", "Healthcare & Medical", "english", "short"),
    ("filled up gas", "Transportation", "english", "short"),
    ("Netflix monthly fee", "Entertainment & Recreation", "english", "short"),
    ("sent money to family", "Financial Services", "english", "short"),
    ("new shirt from mall", "Shopping & Retail", "english", "short"),
    ("parking ticket fine", "Government & Legal", "english", "short"),
    ("mosque donation box", "Charity & Donations", "english", "short"),

    # ── ENGLISH MEDIUM (15) ──────────────────────────────────────────────
    ("went to starbucks with friends after work", "Food & Dining", "english", "medium"),
    ("electricity bill came higher this month unfortunately", "Utilities & Services", "english", "medium"),
    ("bought vegetables and chicken from the supermarket", "Food & Dining", "english", "medium"),
    ("annual health checkup at the clinic today", "Healthcare & Medical", "english", "medium"),
    ("took uber to airport early morning", "Transportation", "english", "medium"),
    ("spotify premium subscription just renewed again", "Entertainment & Recreation", "english", "medium"),
    ("transferred some cash to my savings account", "Financial Services", "english", "medium"),
    ("got new shoes and jacket from mall", "Shopping & Retail", "english", "medium"),
    ("paid the speeding ticket from last week", "Government & Legal", "english", "medium"),
    ("monthly donation to local charity as usual", "Charity & Donations", "english", "medium"),
    ("bought lunch at that new burger place downtown", "Food & Dining", "english", "medium"),
    ("phone bill payment for this month is done", "Utilities & Services", "english", "medium"),
    ("dentist appointment for cleaning my teeth", "Healthcare & Medical", "english", "medium"),
    ("bus fare to work and back home", "Transportation", "english", "medium"),
    ("renewed my gym membership for another year", "Entertainment & Recreation", "english", "medium"),

    # ── ENGLISH LONG (10) ────────────────────────────────────────────────
    ("i went to the restaurant with my family yesterday evening and we ordered pizza burgers and drinks it was expensive but delicious", "Food & Dining", "english", "long"),
    ("the internet bill arrived today and its higher than last month because we upgraded to faster speed", "Utilities & Services", "english", "long"),
    ("i did my monthly grocery shopping at carrefour and bought rice chicken vegetables fruits milk and cleaning supplies", "Food & Dining", "english", "long"),
    ("i had an appointment with the specialist doctor for my back pain and he prescribed some medicine and physiotherapy", "Healthcare & Medical", "english", "long"),
    ("i took a taxi to the meeting because my car broke down and i was running late so i had no choice", "Transportation", "english", "long"),
    ("i bought tickets for the concert next month online and also paid for parking reservation in advance", "Entertainment & Recreation", "english", "long"),
    ("i withdrew cash from the atm because i needed to pay someone who doesnt accept card payments", "Financial Services", "english", "long"),
    ("i went shopping for new clothes and ended up buying two shirts three pairs of socks and a belt from the sale section", "Shopping & Retail", "english", "long"),
    ("i finally paid the traffic violation fine that i had been postponing for weeks now its settled", "Government & Legal", "english", "long"),
    ("i donated to the charity fundraiser campaign at work because they are helping families affected by floods", "Charity & Donations", "english", "long"),

    # ── ARABIC SHORT (10) ────────────────────────────────────────────────
    ("شريت قهوة الصبح", "Food & Dining", "arabic", "short"),
    ("دفعت فاتورة الكهرباء", "Utilities & Services", "arabic", "short"),
    ("رحت السوبرماركت", "Food & Dining", "arabic", "short"),
    ("موعد عند الدكتور", "Healthcare & Medical", "arabic", "short"),
    ("عبيت بنزين", "Transportation", "arabic", "short"),
    ("اشتراك نتفلكس", "Entertainment & Recreation", "arabic", "short"),
    ("حولت فلوس", "Financial Services", "arabic", "short"),
    ("شريت بلوزة جديدة", "Shopping & Retail", "arabic", "short"),
    ("غرامة مخالفة", "Government & Legal", "arabic", "short"),
    ("تبرعت للجمعية", "Charity & Donations", "arabic", "short"),

    # ── ARABIC MEDIUM (15) ───────────────────────────────────────────────
    ("رحت مطعم نانا مع العيلة وطلبنا برجر وبطاطس", "Food & Dining", "arabic", "medium"),
    ("فاتورة الماي جات اليوم والحمدلله مو غالية", "Utilities & Services", "arabic", "medium"),
    ("شريت خضار ولحم من السوق المركزي", "Food & Dining", "arabic", "medium"),
    ("رحت المستشفى عشان الكشف الدوري السنوي", "Healthcare & Medical", "arabic", "medium"),
    ("ركبت تاكسي للمطار الساعة خمس الفجر", "Transportation", "arabic", "medium"),
    ("جددت اشتراك سبوتفاي الشهر هذا", "Entertainment & Recreation", "arabic", "medium"),
    ("حولت مبلغ لحساب التوفير حقي", "Financial Services", "arabic", "medium"),
    ("شريت حذاء وجاكيت من المول", "Shopping & Retail", "arabic", "medium"),
    ("دفعت مخالفة السرعة اللي من الاسبوع الماضي", "Government & Legal", "arabic", "medium"),
    ("التبرع الشهري للجمعية الخيرية", "Charity & Donations", "arabic", "medium"),
    ("طلبت غداء من مطعم التوصيل", "Food & Dining", "arabic", "medium"),
    ("سددت فاتورة الجوال الشهرية", "Utilities & Services", "arabic", "medium"),
    ("موعد مع دكتور الاسنان للتنظيف", "Healthcare & Medical", "arabic", "medium"),
    ("أجرة الباص رايح جاي من الشغل", "Transportation", "arabic", "medium"),
    ("جددت عضوية النادي الرياضي سنة كاملة", "Entertainment & Recreation", "arabic", "medium"),

    # ── ARABIC LONG (10) ─────────────────────────────────────────────────
    ("رحت المطعم امس مع الاهل وطلبنا بيتزا وباستا ومشروبات وحلى وكان الحساب غالي بس كان طعمه ممتاز", "Food & Dining", "arabic", "long"),
    ("فاتورة الانترنت جات اليوم واكتشفت انها اغلى من الشهر الماضي لان رفعنا سرعة الباقة", "Utilities & Services", "arabic", "long"),
    ("سويت تسوق شهري كبير من كارفور وشريت رز دجاج خضار فواكه حليب ومستلزمات تنظيف كثيرة", "Food & Dining", "arabic", "long"),
    ("رحت للدكتور المختص عشان الام الظهر اللي عندي ووصف لي علاج وجلسات علاج طبيعي", "Healthcare & Medical", "arabic", "long"),
    ("ركبت تاكسي للاجتماع لان سيارتي خربانة وكنت متأخر وما كان عندي خيار ثاني", "Transportation", "arabic", "long"),
    ("شريت تذاكر الحفلة الموسيقية الشهر الجاي من النت وكمان دفعت حجز موقف سيارة مقدما", "Entertainment & Recreation", "arabic", "long"),
    ("سحبت كاش من الصراف الالي لان كان لازم ادفع لشخص ما يقبل بطاقة ائتمان", "Financial Services", "arabic", "long"),
    ("رحت اتسوق ملابس جديدة واخذت قميصين وثلاث شرابات وحزام من قسم التخفيضات", "Shopping & Retail", "arabic", "long"),
    ("اخيرا دفعت غرامة المخالفة المرورية اللي كنت اأجلها من اسابيع والحمدلله خلصت", "Government & Legal", "arabic", "long"),
    ("تبرعت لحملة جمع التبرعات في الشغل لانهم يساعدون عائلات متضررة من السيول", "Charity & Donations", "arabic", "long"),

    # ── MIXED SHORT (5) ──────────────────────────────────────────────────
    ("اكلت في KFC اليوم", "Food & Dining", "mixed", "short"),
    ("دفعت Netflix subscription", "Entertainment & Recreation", "mixed", "short"),
    ("رحت Doctor للكشف", "Healthcare & Medical", "mixed", "short"),
    ("شريت من Amazon", "Shopping & Retail", "mixed", "short"),
    ("ركبت Uber للمول", "Transportation", "mixed", "short"),

    # ── MIXED MEDIUM (5) ─────────────────────────────────────────────────
    ("رحت Starbucks مع صاحبي وشربنا قهوة", "Food & Dining", "mixed", "medium"),
    ("دفعت electricity bill من تطبيق البنك", "Utilities & Services", "mixed", "medium"),
    ("رحت Pharmacy وشريت medicine للبرد", "Healthcare & Medical", "mixed", "medium"),
    ("حولت money لحساب savings الخاص بي", "Financial Services", "mixed", "medium"),
    ("شريت shoes جديدة من Nike store", "Shopping & Retail", "mixed", "medium"),

    # ── MIXED LONG (5) ───────────────────────────────────────────────────
    ("رحت McDonald's مع الاولاد وطلبنا happy meal وchicken nuggets وفرنش فرايز وكان الحساب تقريبا مية ريال", "Food & Dining", "mixed", "long"),
    ("دفعت internet bill اليوم من موقع stc وكانت الفاتورة اغلى شوي من الشهر الماضي", "Utilities & Services", "mixed", "long"),
    ("رحت Hospital لان كان عندي موعد مع specialist doctor عشان الام الركبة والمفاصل", "Healthcare & Medical", "mixed", "long"),
    ("ركبت Careem من البيت للoffice الصبح لان سيارتي كانت عند الwarsha للصيانة", "Transportation", "mixed", "long"),
    ("شريت clothes جديدة من Zara في المول واخذت shirt وpants وjacket من التخفيضات", "Shopping & Retail", "mixed", "long"),
]


def clean_text(text: str) -> str:
    """Same preprocessing as the API pipeline"""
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


def test_realworld():
    print("="*70)
    print("REAL-WORLD CONVERSATIONAL QUERY TEST — 100 queries")
    print("="*70)
    print(f"Model: LightGBM (v3 winner)")
    print(f"Queries: {len(QUERIES)}")
    
    # Load model
    model = joblib.load(TRAINED_DIR / "v3" / "lightgbm.pkl")
    tfidf = joblib.load(PREP_DIR / "v3" / "tfidf.pkl")
    le    = joblib.load(PREP_DIR / "v3" / "label_encoder.pkl")
    
    results = []
    response_times = []
    
    print(f"\nRunning predictions...")
    for i, (query, true_cat, lang, length) in enumerate(QUERIES, 1):
        clean = clean_text(query)
        X     = tfidf.transform([clean])
        
        t0       = time.perf_counter()
        pred_idx = model.predict(X)[0]
        resp_ms  = (time.perf_counter() - t0) * 1000
        
        pred_cat = le.inverse_transform([pred_idx])[0]
        correct  = pred_cat == true_cat
        
        response_times.append(resp_ms)
        results.append({
            "query"      : query,
            "true"       : true_cat,
            "predicted"  : pred_cat,
            "correct"    : correct,
            "language"   : lang,
            "length"     : length,
            "word_count" : len(query.split()),
            "response_ms": round(resp_ms, 3)
        })
        
        status = "✓" if correct else "✗"
        print(f"  {i:3d}. {status}  {lang:7s} {length:6s}  {query[:50]:<50s}  →  {pred_cat}")
    
    df = pd.DataFrame(results)
    
    # ── Overall Accuracy ─────────────────────────────────────────────────
    overall_acc = df["correct"].mean() * 100
    print(f"\n{'='*70}")
    print(f"OVERALL ACCURACY: {overall_acc:.2f}%  ({df['correct'].sum()}/{len(df)})")
    print(f"{'='*70}")
    
    # ── Per-Language Breakdown ───────────────────────────────────────────
    print(f"\nPER-LANGUAGE ACCURACY:")
    lang_acc = df.groupby("language").agg({
        "correct": ["sum", "count", "mean"]
    }).round(4)
    lang_acc.columns = ["correct", "total", "accuracy"]
    lang_acc["accuracy"] = lang_acc["accuracy"] * 100
    for lang in ["arabic", "english", "mixed"]:
        row = lang_acc.loc[lang]
        print(f"  {lang.capitalize():<10}: {row['accuracy']:>6.2f}%  "
              f"({int(row['correct'])}/{int(row['total'])})")
    
    # ── Per-Length Breakdown ─────────────────────────────────────────────
    print(f"\nPER-LENGTH ACCURACY:")
    len_acc = df.groupby("length").agg({
        "correct": ["sum", "count", "mean"]
    }).round(4)
    len_acc.columns = ["correct", "total", "accuracy"]
    len_acc["accuracy"] = len_acc["accuracy"] * 100
    for length in ["short", "medium", "long"]:
        row = len_acc.loc[length]
        print(f"  {length.capitalize():<10}: {row['accuracy']:>6.2f}%  "
              f"({int(row['correct'])}/{int(row['total'])})")
    
    # ── Response Time ────────────────────────────────────────────────────
    avg_resp = sum(response_times) / len(response_times)
    print(f"\nAVERAGE RESPONSE TIME: {avg_resp:.3f} ms")
    
    # ── Save detailed CSV ────────────────────────────────────────────────
    df.to_csv(RESULTS_DIR / "realworld_predictions.csv", index=False)
    print(f"\nDetailed results saved: tests/results/realworld_predictions.csv")
    
    # ── Confusion Matrix ─────────────────────────────────────────────────
    y_true = le.transform(df["true"])
    y_pred = le.transform(df["predicted"])
    cm     = confusion_matrix(y_true, y_pred)
    cm_pct = cm.astype(float) / cm.sum(axis=1, keepdims=True) * 100
    
    fig, ax = plt.subplots(figsize=(11, 9))
    sns.heatmap(cm_pct, annot=True, fmt=".1f", cmap="Purples",
                xticklabels=le.classes_, yticklabels=le.classes_,
                ax=ax, cbar_kws={"label": "Accuracy %"}, linewidths=0.5)
    ax.set_title(f"Real-World Test — Confusion Matrix  ({overall_acc:.2f}% acc)", 
                 color=PURPLE, fontsize=13)
    ax.set_xlabel("Predicted", fontsize=11)
    ax.set_ylabel("True", fontsize=11)
    ax.tick_params(axis="x", rotation=45)
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "08_realworld_confusion.png", dpi=130, bbox_inches="tight")
    plt.close()
    
    # ── Language × Length Heatmap ────────────────────────────────────────
    pivot = df.pivot_table(index="language", columns="length", 
                           values="correct", aggfunc="mean") * 100
    pivot = pivot.reindex(["arabic","english","mixed"])
    pivot = pivot[["short","medium","long"]]
    
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="Purples",
                ax=ax, linewidths=1, cbar_kws={"label": "Accuracy %"})
    ax.set_title("Real-World Accuracy — Language × Query Length", color=PURPLE)
    ax.set_xlabel("Query Length")
    ax.set_ylabel("Language")
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "09_language_length_heatmap.png", dpi=130, bbox_inches="tight")
    plt.close()
    
    # ── Per-Category Accuracy ────────────────────────────────────────────
    cat_acc = df.groupby("true")["correct"].mean().sort_values(ascending=False) * 100
    fig, ax = plt.subplots(figsize=(10, 6))
    colors  = [PURPLE if v >= 95 else "#60a5fa" if v >= 85 else "#f87171" for v in cat_acc]
    bars    = ax.barh(cat_acc.index, cat_acc.values, color=colors)
    for bar, v in zip(bars, cat_acc.values):
        ax.text(v + 0.5, bar.get_y() + bar.get_height()/2, 
                f"{v:.1f}%", va="center", fontsize=9)
    ax.set_xlabel("Accuracy %")
    ax.set_title("Real-World Accuracy per Category", color=PURPLE)
    ax.invert_yaxis()
    ax.axvline(90, color="white", ls="--", alpha=0.3)
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "10_per_category_realworld.png", dpi=130, bbox_inches="tight")
    plt.close()
    
    print(f"\nCharts saved:")
    print(f"  - tests/results/08_realworld_confusion.png")
    print(f"  - tests/results/09_language_length_heatmap.png")
    print(f"  - tests/results/10_per_category_realworld.png")
    
    # ── Classification Report ────────────────────────────────────────────
    print(f"\n{'='*70}")
    print("CLASSIFICATION REPORT (macro avg)")
    print(f"{'='*70}")
    report = classification_report(y_true, y_pred, target_names=le.classes_,
                                    zero_division=0, digits=3)
    print(report)
    
    # ── Errors Analysis ──────────────────────────────────────────────────
    errors = df[~df["correct"]]
    if len(errors) > 0:
        print(f"\n{'='*70}")
        print(f"ERRORS ({len(errors)} misclassifications):")
        print(f"{'='*70}")
        for idx, row in errors.iterrows():
            print(f"\n  {row['language']:7s} {row['length']:6s}  |  {row['query']}")
            print(f"    True: {row['true']:<30}  Predicted: {row['predicted']}")
    
    print(f"\n{'='*70}")
    print(f"DONE — Real-world test complete")
    print(f"{'='*70}")


if __name__ == "__main__":
    test_realworld()
