"""
Stress Tests — Edge Cases & Production Scenarios
=================================================
Tests the realistic model against:
  1. Very short queries (1-2 words)
  2. Very long queries (30+ words)
  3. Misspellings and typos
  4. Ambiguous cases (could be multiple categories)
  5. Negations ("didn't buy", "cancelled")
  6. Numbers and amounts only
  7. Mixed scripts (Arabic + English in same word)
  8. Slang and colloquial language
  9. Batch processing (100 queries in one go)
  10. Response time under load
"""

import time, joblib
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
MODEL_DIR = Path(__file__).parent / "trained" / "realistic"
RESULTS_DIR = Path(__file__).parent / "results"

# Load model
lr = joblib.load(MODEL_DIR / "logistic_regression.pkl")
tfidf = joblib.load(Path(__file__).parent / "prepared" / "realistic" / "tfidf.pkl")
le = joblib.load(Path(__file__).parent / "prepared" / "realistic" / "label_encoder.pkl")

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
    proba = lr.predict_proba(X)[0]
    conf = float(proba[pred])
    return le.inverse_transform([pred])[0], conf

# ========================================================================
# TEST SUITE
# ========================================================================

TESTS = {
    "1. Very Short (1-2 words)": [
        ("coffee", "Food & Dining"),
        ("doctor", "Healthcare & Medical"),
        ("bus", "Transportation"),
        ("electricity", "Utilities & Services"),
        ("shirt", "Shopping & Retail"),
        ("gym", "Entertainment & Recreation"),
        ("transfer", "Financial Services"),
        ("donation", "Charity & Donations"),
        ("fine", "Government & Legal"),
        ("salary", "Income"),
        ("قهوة", "Food & Dining"),
        ("دكتور", "Healthcare & Medical"),
        ("كهرباء", "Utilities & Services"),
    ],
    
    "2. Very Long (30+ words)": [
        ("yesterday i went to the grocery store in the morning and bought a lot of things including vegetables fruits meat chicken rice pasta bread milk eggs cheese and also some cleaning supplies and paid around two hundred riyals at the checkout", "Food & Dining"),
        ("i had to visit the hospital emergency room late at night because i was feeling very sick with high fever and stomach pain and the doctor examined me and ordered blood tests and gave me prescription medicine and told me to rest for three days", "Healthcare & Medical"),
        ("my monthly electricity bill arrived today in the mail and when i opened it i was shocked because the amount was much higher than usual probably because we have been using the air conditioning constantly due to the hot weather this summer", "Utilities & Services"),
    ],
    
    "3. Misspellings & Typos": [
        ("bough coffe this mornig", "Food & Dining"),
        ("payed electrisity bil", "Utilities & Services"),
        ("tranferred mony to savigns", "Financial Services"),
        ("docter checkup tomorow", "Healthcare & Medical"),
        ("شريت قهوه من سترباكس", "Food & Dining"),  # Arabic typos
        ("دفعت فتوره الكهرب", "Utilities & Services"),
    ],
    
    "4. Ambiguous Cases": [
        ("paid 500", None),  # Could be utilities, shopping, services
        ("got money", "Income"),  # Income or financial?
        ("hospital parking", "Transportation"),  # Transportation or Healthcare?
        ("pharmacy delivery", "Healthcare & Medical"),  # Healthcare or Transportation?
        ("supermarket taxi", "Transportation"),  # Food or Transport?
        ("online subscription", "Entertainment & Recreation"),  # Entertainment or Utilities?
    ],
    
    "5. Negations": [
        ("didnt buy groceries today", "Food & Dining"),  # Still mentions food
        ("cancelled doctor appointment", "Healthcare & Medical"),
        ("refused to pay the fine", "Government & Legal"),
        ("ما شريت شي", "Shopping & Retail"),
        ("ما رحت المستشفى", "Healthcare & Medical"),
    ],
    
    "6. Numbers Only / Minimal Context": [
        ("100 riyal", None),
        ("paid 50", None),
        ("50 ريال", None),
        ("حولت 200", "Financial Services"),
    ],
    
    "7. Mixed Scripts (Arabizi)": [
        ("ro7t starbucks", "Food & Dining"),  # رحت
        ("dfa3t bill", "Utilities & Services"),  # دفعت
        ("a5adt taxi", "Transportation"),  # اخذت
        ("3and doctor", "Healthcare & Medical"),  # عند
    ],
    
    "8. Slang & Colloquial": [
        ("grabbed some grub", "Food & Dining"),
        ("hit the gym bro", "Entertainment & Recreation"),
        ("doc gave me pills", "Healthcare & Medical"),
        ("sent cash to fam", "Financial Services"),
        ("رحت السوق بسرعه", "Food & Dining"),
        ("كلمت الدكتور بالتلفون", "Healthcare & Medical"),
    ],
    
    "9. Compound Actions": [
        ("bought groceries and filled gas", "Food & Dining"),  # First action wins?
        ("went to doctor then pharmacy", "Healthcare & Medical"),
        ("paid electricity and water bills", "Utilities & Services"),
        ("شريت اكل و ركبت تاكسي", "Food & Dining"),
    ],
    
    "10. Real Errors (from previous test)": [
        ("bought groceries today", "Food & Dining"),
        ("doctor checkup", "Healthcare & Medical"),
        ("filled up gas", "Transportation"),
        ("Netflix monthly fee", "Entertainment & Recreation"),
        ("parking ticket fine", "Government & Legal"),
        ("mosque donation box", "Charity & Donations"),
    ],
}

print("="*80)
print("STRESS TESTS — Edge Cases & Production Scenarios")
print("="*80)
print(f"Model: Logistic Regression (trained on realistic conversational data)")
print(f"Total test cases: {sum(len(cases) for cases in TESTS.values())}")
print()

all_results = []
total_correct = 0
total_cases = 0

for test_name, cases in TESTS.items():
    print(f"\n{test_name}")
    print("-" * 80)
    
    correct = 0
    for query, expected in cases:
        pred_cat, conf = predict(query)
        
        if expected is None:
            status = "⚠"
            is_correct = None
        else:
            is_correct = pred_cat == expected
            correct += is_correct
            total_correct += is_correct
            status = "✓" if is_correct else "✗"
        
        total_cases += (expected is not None)
        
        all_results.append({
            "test_group": test_name,
            "query": query,
            "expected": expected,
            "predicted": pred_cat,
            "confidence": round(conf, 3),
            "correct": is_correct
        })
        
        print(f"  {status}  {query[:50]:<50s} → {pred_cat:<30s} ({conf:.1%})")
    
    if any(exp is not None for _, exp in cases):
        accuracy = correct / sum(1 for _, exp in cases if exp is not None) * 100
        print(f"  Accuracy: {accuracy:.1f}% ({correct}/{sum(1 for _, exp in cases if exp is not None)})")

print("\n" + "="*80)
print(f"OVERALL ACCURACY: {total_correct / total_cases * 100:.1f}% ({total_correct}/{total_cases})")
print("="*80)

# ========================================================================
# LOAD TEST — Batch Processing
# ========================================================================

print("\n" + "="*80)
print("LOAD TEST — Batch Processing")
print("="*80)

batch_queries = [
    "grabbed coffee", "paid electricity", "doctor visit", "bought shirt",
    "took uber", "gym membership", "transferred money", "donated to charity",
    "parking fine", "got salary", "شريت قهوة", "دفعت فاتورة",
] * 10  # 120 queries

print(f"Processing {len(batch_queries)} queries in batch...")
t0 = time.time()
batch_results = [predict(q) for q in batch_queries]
batch_time = time.time() - t0

print(f"  Total time: {batch_time:.2f}s")
print(f"  Avg per query: {batch_time / len(batch_queries) * 1000:.2f}ms")
print(f"  Throughput: {len(batch_queries) / batch_time:.1f} queries/sec")

# ========================================================================
# RESPONSE TIME TEST — Single Query Latency
# ========================================================================

print("\n" + "="*80)
print("RESPONSE TIME TEST — Single Query Latency")
print("="*80)

test_queries = [
    "grabbed coffee this morning",
    "paid electricity bill",
    "doctor checkup",
    "شريت من السوبرماركت",
]

for q in test_queries:
    times = []
    for _ in range(100):
        t = time.perf_counter()
        predict(q)
        times.append((time.perf_counter() - t) * 1000)
    
    avg = sum(times) / len(times)
    p50 = sorted(times)[50]
    p95 = sorted(times)[95]
    p99 = sorted(times)[99]
    
    print(f"  {q[:40]:<40s}  avg={avg:.2f}ms  p50={p50:.2f}ms  p95={p95:.2f}ms  p99={p99:.2f}ms")

# ========================================================================
# SAVE RESULTS
# ========================================================================

df = pd.DataFrame(all_results)
df.to_csv(RESULTS_DIR / "stress_test_results.csv", index=False)

print("\n" + "="*80)
print("ANALYSIS BY TEST GROUP")
print("="*80)

for test_name in TESTS.keys():
    subset = df[df["test_group"] == test_name]
    subset_valid = subset[subset["expected"].notna()]
    if len(subset_valid) > 0:
        acc = subset_valid["correct"].mean() * 100
        avg_conf = subset_valid["confidence"].mean() * 100
        print(f"{test_name:<45s}  Acc: {acc:>5.1f}%  Avg Conf: {avg_conf:.1f}%")

print("\n" + "="*80)
print("ERRORS (Expected vs Predicted)")
print("="*80)

errors = df[df["correct"] == False]
if len(errors) > 0:
    for _, row in errors.iterrows():
        print(f"\n  Query: {row['query']}")
        print(f"    Expected:  {row['expected']}")
        print(f"    Predicted: {row['predicted']} ({row['confidence']:.1%})")
else:
    print("  No errors!")

print("\n" + "="*80)
print(f"Results saved: tests/results/stress_test_results.csv")
print("="*80)
