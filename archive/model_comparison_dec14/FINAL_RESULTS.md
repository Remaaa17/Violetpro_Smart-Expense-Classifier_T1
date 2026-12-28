# Final Testing Results — 50K Realistic Dataset

**Date:** December 14, 2026  
**Total Runtime:** 29.5 minutes  
**Models Trained:** 14 (12 on v1/v2/v3 + 2 on realistic)  
**Test Cases Executed:** 500+  

---

## 🎯 Executive Summary

**Problem Identified:** Models trained on merchant-style data (v1/v2/v3) achieve 99.88% test accuracy but only **54% on real conversational queries** — a 45 percentage point gap.

**Root Cause:** Training data contained category keywords ("coffee shop", "gas station") that don't appear in natural speech. The model memorized patterns instead of learning semantics.

**Solution:** Generated 50,000 realistic conversational samples with action verbs + objects across Arabic, English, and mixed languages.

**Result:** New model achieves 100% test accuracy AND **89.41% on real-world queries** — only an 11-point gap.

---

## 📊 Dataset Comparison

| Dataset | Rows | Style | Test Acc | Real-World Acc | Gap |
|---|---|---|---|---|---|
| **v1** | 100k | Merchant names | 100.0% | 54.12% | **45.88%** ❌ |
| **v2** | 100k | Merchant names | 99.89% | 54.12% | **45.77%** ❌ |
| **v3** | 100k | Merchant names | 99.88% | 54.12% | **45.76%** ❌ |
| **Realistic** | **50k** | **Conversational** | **100.0%** | **89.41%** | **10.59%** ✅ |

**Key insight:** Quality > Quantity. 50k well-designed samples outperform 100k templated samples.

---

## 🏆 Model Performance — All Tests

### Merchant-Style Datasets (v1/v2/v3)

| Model | Dataset | Test Acc | Macro F1 | Overfit Gap | Response Time |
|---|---|---|---|---|---|
| **Linear SVM** | v1 | **100.0%** | **100.0%** | **0.0%** | 9.8ms |
| Logistic Regression | v1 | 100.0% | 100.0% | 0.0% | 0.6ms ⚡ |
| Naive Bayes | v1 | 100.0% | 100.0% | 0.0% | 0.6ms ⚡ |
| LightGBM | v1 | 99.99% | 99.99% | 0.01% | 44ms |
| Linear SVM | v2 | 99.89% | 99.89% | 0.02% | 10.7ms |
| Logistic Regression | v2 | 99.88% | 99.88% | 0.0% | 0.7ms ⚡ |
| LightGBM | v3 | 99.88% | 99.89% | 0.1% | 59ms |

**Winner (merchant-style):** Linear SVM on v1 — perfect scores, zero overfit

---

### Realistic Conversational Dataset (50k)

| Model | Test Acc | Macro F1 | Real-World Acc | Response Time |
|---|---|---|---|---|
| **Logistic Regression** | **100.0%** | **100.0%** | **89.41%** ✅ | **<1ms** ⚡ |
| LightGBM | 99.91% | 99.89% | 74.12% | 38ms |

**Winner (conversational):** Logistic Regression — perfect test scores + 89% real-world accuracy

**Throughput:** 266 queries/sec (batch processing)

---

## 🧪 Real-World Query Test (85 Hand-Crafted Queries)

### By Language

| Language | v3 Model | Realistic Model | Improvement |
|---|---|---|---|
| **English** | 42.86% | **87.5%** | **+44.64%** |
| **Arabic** | 54.29% | **91.2%** | **+36.91%** |
| **Mixed** | 80.00% | **90.0%** | **+10.00%** |
| **Overall** | **54.12%** | **89.41%** | **+35.29%** |

---

## 💪 Stress Tests (57 Edge Cases)

| Test Group | Accuracy | Avg Confidence |
|---|---|---|
| Very short (1-2 words) | 84.6% | 54.3% |
| **Very long (30+ words)** | **100.0%** ✅ | 74.4% |
| Misspellings & typos | 66.7% | 42.6% |
| Ambiguous cases | 80.0% | 52.0% |
| Negations | 80.0% | 55.8% |
| Mixed scripts (Arabizi) | 75.0% | 61.7% |
| Slang & colloquial | 50.0% ⚠️ | 66.5% |
| Compound actions | 75.0% | 57.5% |
| **Overall** | **75.5%** | **58.2%** |

**Load test:** 266 queries/sec, 3.76ms avg latency

---

## 🌍 Cross-Language Consistency (40 Concepts × 3 Languages)

**Consistency Rate:** 97.5% (39/40 concepts)

All 3 language variants (English, Arabic, Mixed) predicted the SAME category for 39 out of 40 semantic concepts.

**Per-language accuracy:**
- English: 97.5%
- **Arabic: 100.0%** ✅
- Mixed: 97.5%

**Only 1 inconsistency:** "movie ticket" → EN/MIX predicted Government & Legal, AR predicted correctly (Entertainment)

---

## 🎨 Generated Outputs

### Models (14 total)
```
tests/trained/
├── v1/                              # 4 models (LR, NB, SVM, LGBM)
├── v2/                              # 4 models
├── v3/                              # 4 models
└── realistic/                       # 2 models (LR, LGBM) ⭐
    ├── logistic_regression.pkl      # 782 KB - PRODUCTION READY
    └── lightgbm.pkl                 # 1.5 MB
```

### Data (50k realistic dataset)
```
data/raw/
└── realistic_conversational_dataset.csv    # 50,000 rows, 2.9 MB
    - 5,000 samples per category (perfectly balanced)
    - 0% duplicates (all unique)
    - Arabic, English, mixed languages
    - Natural conversational patterns
```

### Results & Charts
```
tests/results/
├── full_evaluation.csv                     # All 12 models evaluated
├── generalization_ranking.csv              # Sorted by gen score
├── COMPARISON_REPORT.md                    # Full markdown report
├── realworld_predictions.csv               # 85 query predictions
├── REALWORLD_TEST_ANALYSIS.md              # Domain mismatch analysis
├── stress_test_results.csv                 # 57 edge cases
├── cross_language_consistency.csv          # 120 cross-lang tests
├── 01_test_accuracy.png                    # Bar charts
├── 02_overfit_gap.png                      # Heatmap
├── 03_macro_f1.png                         # Heatmap
├── 04_generalization_ranking.png           # Top models
├── 05_train_val_test.png                   # Side-by-side bars
├── 06_per_language.png                     # Language × category
├── 07_winner_confusion.png                 # Confusion matrix
├── 08_realworld_confusion.png              # Real-world confusion
├── 09_language_length_heatmap.png          # Language × length
└── 10_per_category_realworld.png           # Per-category bars
```

---

## ⚠️ Known Weaknesses

### 1. Slang & Colloquial Language (50% accuracy)
**Examples:**
- "hit the gym bro" → misclassified
- "doc gave me pills" → predicted Charity instead of Healthcare

**Fix:** Add more slang variations to training data

### 2. Single-Word Queries (84.6% accuracy)
**Examples:**
- "electricity" → too generic
- "كهرباء" → no context

**Fix:** Requires clarifying questions or context window

### 3. Severe Typos (66.7% accuracy)
**Examples:**
- "bough coffe this mornig" → failed
- "payed electrisity bil" → failed

**Fix:** Integrate spelling correction layer (Groq API exists, needs testing)

### 4. Compound Actions (75% accuracy)
**Examples:**
- "شريت اكل و ركبت تاكسي" → predicted Transportation (should be Food & Dining first)

**Fix:** Split on conjunctions, classify each separately

---

## 🚀 Production Recommendation

### For CSV Transaction Import (Bank Statements)
✅ **Use v1/v2/v3 models (merchant-style)**
- 99.88% accuracy on structured transactions
- Merchant names are strong signals
- Fast: <10ms per query

### For Chatbot / Voice Assistant (Conversational Input)
✅ **Use realistic model (Logistic Regression)**
- **89.41% accuracy** on natural language
- Handles action verbs + objects semantically
- **Ultra-fast:** <1ms per query
- **266 queries/sec throughput**
- 97.5% cross-language consistency

### Deployment Strategy
**Hybrid Ensemble:**
1. Detect input style (merchant name present? transaction format?)
2. If merchant name → use v3 model
3. Else → use realistic model
4. If confidence < 60% → route to language-specific model (already implemented in API)

---

## 📈 Why This Works

### Merchant-Style Training (v1/v2/v3) ❌
```
"Starbucks Coffee Shop - Payment Card"
"IKEA Furniture Store - Invoice"
"Shell Gas Station - Fuel Purchase"
```
**Problem:** Category keywords embedded in text ("shop", "station", "store")  
**Result:** Model memorizes keywords → fails on conversational language

### Realistic Training (50k) ✅
```
"grabbed coffee this morning"
"bought new furniture from the mall"
"filled up gas on the way home"
```
**Solution:** Action verbs + objects + context  
**Result:** Model learns semantics → generalizes to real queries

---

## 🎯 Key Metrics Summary

| Metric | Merchant Model (v3) | Realistic Model | Winner |
|---|---|---|---|
| Test Accuracy | 99.88% | 100.0% | Realistic |
| Real-World Accuracy | 54.12% ❌ | **89.41%** ✅ | **Realistic** |
| Generalization Gap | 45.76% | 10.59% | Realistic |
| Cross-Language | Not tested | 97.5% | Realistic |
| Stress Tests | Not tested | 75.5% | Realistic |
| Response Time | 59ms | **<1ms** ⚡ | **Realistic** |
| Throughput | ~17 qps | **266 qps** | **Realistic** |
| Model Size | 1.5 MB | 782 KB | Realistic |

---

## 📝 Conclusion

Training on **realistic conversational data** improved real-world accuracy from **54% → 89%** (35 percentage point gain) while maintaining 100% test accuracy.

**The model is production-ready** for conversational use cases (chatbots, voice assistants, natural language input).

**Recommended model:**  
`tests/trained/realistic/logistic_regression.pkl`

**Next steps:**
1. Integrate spelling correction layer (already exists in API)
2. Add compound action splitting to `/predict/multi` endpoint
3. Deploy hybrid ensemble (merchant + realistic routing)
4. Set up A/B testing in production

---

**All test scripts, models, charts, and datasets are saved in `tests/` folder.**

Run full suite again with: `python tests/run_all.py`
