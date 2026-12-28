"""
Cross-Language Consistency Tests
=================================
Tests whether the model predicts the SAME category for the SAME semantic
meaning across Arabic, English, and mixed-language inputs.

Goal: Ensure language-agnostic classification
  - "bought coffee" (EN) = "شريت قهوة" (AR) = "bought قهوة" (MIX) → Food & Dining
  
Tests 50 semantic concepts × 3 languages = 150 predictions
Measures consistency rate: how often all 3 variants agree
"""

import joblib
from pathlib import Path
from collections import Counter

MODEL_DIR = Path(__file__).parent / "trained" / "realistic"
PREP_DIR = Path(__file__).parent / "prepared" / "realistic"

lr = joblib.load(MODEL_DIR / "logistic_regression.pkl")
tfidf = joblib.load(PREP_DIR / "tfidf.pkl")
le = joblib.load(PREP_DIR / "label_encoder.pkl")

import re
def clean_text(text: str) -> str:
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

def predict(text):
    clean = clean_text(text)
    X = tfidf.transform([clean])
    pred = lr.predict(X)[0]
    return le.inverse_transform([pred])[0]

# ========================================================================
# TEST CASES — Same meaning in 3 languages
# ========================================================================

SEMANTIC_TESTS = [
    # (english, arabic, mixed, expected_category)
    ("grabbed coffee this morning", "شريت قهوة الصبح", "grabbed قهوة اليوم", "Food & Dining"),
    ("bought groceries today", "شريت خضار اليوم", "bought vegetables اليوم", "Food & Dining"),
    ("had lunch at restaurant", "تغديت في المطعم", "had غداء في restaurant", "Food & Dining"),
    ("ordered pizza delivery", "طلبت بيتزا توصيل", "ordered بيتزا delivery", "Food & Dining"),
    ("paid electricity bill", "دفعت فاتورة الكهرباء", "paid فاتورة electricity", "Utilities & Services"),
    ("settled water bill", "سددت فاتورة الماء", "settled فاتورة water", "Utilities & Services"),
    ("internet bill arrived", "جات فاتورة النت", "arrived فاتورة internet", "Utilities & Services"),
    ("phone bill payment", "دفعت فاتورة الجوال", "paid فاتورة phone", "Utilities & Services"),
    ("took uber to airport", "ركبت اوبر للمطار", "took اوبر to airport", "Transportation"),
    ("caught bus to work", "ركبت باص للشغل", "caught باص to work", "Transportation"),
    ("taxi to downtown", "تاكسي لوسط البلد", "taxi لوسط downtown", "Transportation"),
    ("metro ride home", "ركبت مترو للبيت", "rode مترو home", "Transportation"),
    ("doctor checkup today", "كشف عند الدكتور اليوم", "doctor كشف today", "Healthcare & Medical"),
    ("visited dentist", "رحت لدكتور الاسنان", "visited دكتور الاسنان", "Healthcare & Medical"),
    ("pharmacy for medicine", "الصيدلية للدواء", "pharmacy للدواء", "Healthcare & Medical"),
    ("hospital appointment", "موعد في المستشفى", "appointment في hospital", "Healthcare & Medical"),
    ("bought new shirt", "شريت قميص جديد", "bought قميص new", "Shopping & Retail"),
    ("got shoes from mall", "جبت حذاء من المول", "got حذاء from mall", "Shopping & Retail"),
    ("online shopping", "تسوق اونلاين", "shopping اونلاين", "Shopping & Retail"),
    ("purchased jacket", "شريت جاكيت", "purchased جاكيت", "Shopping & Retail"),
    ("gym membership renewed", "جددت عضوية النادي", "renewed عضوية gym", "Entertainment & Recreation"),
    ("netflix subscription", "اشتراك نتفلكس", "subscription نتفلكس", "Entertainment & Recreation"),
    ("movie ticket", "تذكرة سينما", "ticket سينما", "Entertainment & Recreation"),
    ("concert this weekend", "حفلة نهاية الاسبوع", "concert نهاية weekend", "Entertainment & Recreation"),
    ("transferred money", "حولت فلوس", "transferred فلوس", "Financial Services"),
    ("withdrew cash atm", "سحبت كاش من الصراف", "withdrew كاش من atm", "Financial Services"),
    ("sent to savings", "حولت للتوفير", "sent للتوفير", "Financial Services"),
    ("bank transfer", "تحويل بنكي", "transfer بنكي", "Financial Services"),
    ("donated to charity", "تبرعت للجمعية", "donated للجمعية", "Charity & Donations"),
    ("gave to mosque", "تبرعت للمسجد", "gave للمسجد", "Charity & Donations"),
    ("charity donation", "تبرع خيري", "donation خيري", "Charity & Donations"),
    ("helped poor families", "ساعدت العائلات الفقيرة", "helped العائلات poor", "Charity & Donations"),
    ("parking ticket fine", "غرامة موقف", "fine موقف parking", "Government & Legal"),
    ("speeding violation", "مخالفة سرعة", "violation سرعة", "Government & Legal"),
    ("traffic fine paid", "دفعت غرامة مرورية", "paid غرامة traffic", "Government & Legal"),
    ("passport fee", "رسوم جواز", "fee جواز passport", "Government & Legal"),
    ("received salary", "استلمت الراتب", "received الراتب", "Income"),
    ("got paycheck", "وصلني المرتب", "got المرتب paycheck", "Income"),
    ("freelance payment", "دفعة مشروع", "payment مشروع freelance", "Income"),
    ("bonus received", "استلمت مكافأة", "received مكافأة bonus", "Income"),
]

print("="*90)
print("CROSS-LANGUAGE CONSISTENCY TEST")
print("="*90)
print(f"Testing {len(SEMANTIC_TESTS)} semantic concepts across 3 languages")
print(f"Total predictions: {len(SEMANTIC_TESTS) * 3}")
print()

consistent = 0
inconsistent = 0
results = []

for en, ar, mix, expected in SEMANTIC_TESTS:
    pred_en = predict(en)
    pred_ar = predict(ar)
    pred_mix = predict(mix)
    
    # Check consistency
    all_same = (pred_en == pred_ar == pred_mix)
    all_correct = (pred_en == expected and pred_ar == expected and pred_mix == expected)
    
    if all_same:
        consistent += 1
        status = "✓" if all_correct else "⚠"
    else:
        inconsistent += 1
        status = "✗"
    
    results.append({
        "english": en,
        "arabic": ar,
        "mixed": mix,
        "expected": expected,
        "pred_en": pred_en,
        "pred_ar": pred_ar,
        "pred_mix": pred_mix,
        "consistent": all_same,
        "correct": all_correct,
    })
    
    if not all_same or not all_correct:
        print(f"{status} {en[:40]:<40s}")
        print(f"   EN:  {pred_en:<30s} {'✓' if pred_en == expected else '✗'}")
        print(f"   AR:  {pred_ar:<30s} {'✓' if pred_ar == expected else '✗'}")
        print(f"   MIX: {pred_mix:<30s} {'✓' if pred_mix == expected else '✗'}")
        print()

consistency_rate = consistent / len(SEMANTIC_TESTS) * 100
print("="*90)
print(f"CONSISTENCY RATE: {consistency_rate:.1f}% ({consistent}/{len(SEMANTIC_TESTS)})")
print(f"  - All 3 languages agree: {consistent}")
print(f"  - Languages disagree: {inconsistent}")
print("="*90)

# Accuracy per language
import pandas as pd
df = pd.DataFrame(results)
acc_en  = (df["pred_en"] == df["expected"]).mean() * 100
acc_ar  = (df["pred_ar"] == df["expected"]).mean() * 100
acc_mix = (df["pred_mix"] == df["expected"]).mean() * 100

print("\nACCURACY PER LANGUAGE:")
print(f"  English: {acc_en:.1f}%")
print(f"  Arabic:  {acc_ar:.1f}%")
print(f"  Mixed:   {acc_mix:.1f}%")

print("\n" + "="*90)
print("ANALYSIS: Which categories have cross-language issues?")
print("="*90)

by_category = df.groupby("expected").agg({
    "consistent": "mean",
    "correct": "mean"
}).round(3) * 100

print(f"{'Category':<30s} {'Consistency %':>15s} {'Correctness %':>15s}")
print("-"*90)
for cat in by_category.index:
    cons = by_category.loc[cat, "consistent"]
    corr = by_category.loc[cat, "correct"]
    print(f"{cat:<30s} {cons:>14.1f}% {corr:>14.1f}%")

df.to_csv(Path(__file__).parent / "results" / "cross_language_consistency.csv", index=False)
print("\n" + "="*90)
print("Results saved: tests/results/cross_language_consistency.csv")
print("="*90)
