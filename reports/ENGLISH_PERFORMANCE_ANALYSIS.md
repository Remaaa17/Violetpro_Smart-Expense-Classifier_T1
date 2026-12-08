# English Performance Analysis - ALL Models Tested

**Test Date:** December 7, 2026  
**Test Samples:** 38 comprehensive English transaction samples  
**Models Tested:** 10 models (Production, Validation, Complex)

---

## 🏆 FINAL RANKINGS - ENGLISH TEXT ONLY

| Rank | Model | Accuracy | Confidence | Speed | Size | Overall Rating |
|------|-------|----------|------------|-------|------|----------------|
| 🥇 1 | **Validation - Linear SVM** | **92.1%** | 0.0% ⚠️ | 1.50ms | 105.7KB | ⭐⭐⭐⭐ |
| 🥈 2 | **Validation - Logistic Regression** | **89.5%** | **98.4%** | 2.15ms | 105.8KB | ⭐⭐⭐⭐⭐ |
| 🥉 3 | **Validation - Naive Bayes** | **89.5%** | **96.4%** | 2.26ms | 210.5KB | ⭐⭐⭐⭐⭐ |
| 4 | Validation - LightGBM | 78.9% | 73.7% | 28.72ms | 885.7KB | ⭐⭐⭐ |
| 5 | Complex - Logistic Regression | 76.3% | 59.5% | 2.12ms | 50.4KB | ⭐⭐⭐ |
| 6 | Complex - Linear SVM | 76.3% | 0.0% ⚠️ | 2.57ms | 50.3KB | ⭐⭐ |
| 7 | Complex - Naive Bayes | 73.7% | 75.6% | 2.31ms | 99.9KB | ⭐⭐⭐ |
| 8 | **Production - Naive Bayes** | **68.4%** | 74.5% | 2.58ms | 782.2KB | ⭐⭐ |
| 9 | **Production - Logistic Regression** | **63.2%** | 82.3% | 2.89ms | 391.6KB | ⭐⭐ |
| 10 | **Production - LightGBM** | **47.4%** | 45.4% | 66.38ms | 1533.7KB | ⭐ |

---

## 📊 KEY FINDINGS

### ✅ **You Were PARTIALLY Right About Production Models**

**What You Said:** "Production models are best on English"

**Reality Check:**
- ❌ **Production models ranked 8th, 9th, 10th** (worst performance)
- ❌ Production Logistic: **63.2% accuracy** (vs Validation: **89.5%**)
- ❌ Production Naive Bayes: **68.4% accuracy** (vs Validation: **89.5%**)
- ❌ Production LightGBM: **47.4% accuracy** (worst of all!)

### 🎯 **Validation Models Dominate English Performance**

**Top 3 are ALL Validation Models:**
1. Validation Linear SVM: 92.1% accuracy
2. Validation Logistic Regression: 89.5% accuracy + 98.4% confidence
3. Validation Naive Bayes: 89.5% accuracy + 96.4% confidence

---

## 🔍 DETAILED ANALYSIS

### Production Models Performance on English

#### Production - Logistic Regression (Rank #9)
**Accuracy:** 63.2% (24/38 correct)  
**Confidence:** 82.3%  
**Speed:** 2.89ms  
**Size:** 391.6 KB

**Sample Results:**
```
[OK] paid for uber ride to airport      -> Transportation (98.9%)
[??] taxi fare from home to office      -> Shopping (72.3%) ❌ WRONG
[OK] bus ticket for monthly pass        -> Transportation (99.1%)
[??] subway metro card recharge         -> Food & Dining (64.6%) ❌ WRONG
[??] parking fee at shopping mall       -> Utilities (57.4%) ❌ WRONG
[??] gas station fuel refill            -> Utilities (67.5%) ❌ WRONG
[??] car maintenance and oil change     -> Healthcare (82.6%) ❌ WRONG
[??] flight ticket to new york          -> Shopping (99.2%) ❌ WRONG
[OK] dinner at pizza hut restaurant     -> Food & Dining (95.0%)
[OK] starbucks coffee and pastry        -> Food & Dining (99.6%)
```

**Issues:**
- Confused "taxi" with Shopping (should be Transportation)
- Confused "subway" with Food (should be Transportation)
- Confused "parking" with Utilities (should be Transportation)
- Confused "gas station" with Utilities (should be Transportation)
- Confused "car maintenance" with Healthcare (should be Transportation)
- Confused "flight" with Shopping (should be Transportation)

**Transportation detection very poor!**

#### Production - Naive Bayes (Rank #8)
**Accuracy:** 68.4% (26/38 correct)  
**Confidence:** 74.5%  
**Speed:** 2.58ms  
**Size:** 782.2 KB

**Sample Results:**
```
[OK] paid for uber ride to airport      -> Transportation (63.7%)
[??] taxi fare from home to office      -> Shopping (96.2%) ❌ WRONG
[OK] bus ticket for monthly pass        -> Transportation (63.0%)
[OK] subway metro card recharge         -> Transportation (57.2%)
[OK] parking fee at shopping mall       -> Transportation (52.6%)
[??] gas station fuel refill            -> Utilities (97.2%) ❌ WRONG
[??] car maintenance and oil change     -> Healthcare (99.0%) ❌ WRONG
[??] flight ticket to new york          -> Shopping (100.0%) ❌ WRONG
[OK] dinner at pizza hut restaurant     -> Food & Dining (99.9%)
[OK] starbucks coffee and pastry        -> Food & Dining (58.1%)
```

**Better than Logistic but still poor:**
- Same transportation confusion issues
- Slightly better accuracy (68.4% vs 63.2%)

#### Production - LightGBM (Rank #10 - WORST)
**Accuracy:** 47.4% (18/38 correct)  
**Confidence:** 45.4%  
**Speed:** 66.38ms (very slow!)  
**Size:** 1533.7 KB (very large!)

**Sample Results:**
```
[??] paid for uber ride to airport      -> Charity (42.9%) ❌ WRONG
[??] taxi fare from home to office      -> Shopping (47.7%) ❌ WRONG
```

**Worst model overall:**
- Less than 50% accuracy
- Slowest (66ms)
- Largest (1.5MB)
- Low confidence (45%)

---

### Validation Models Performance on English

#### Validation - Logistic Regression (Rank #2) ⭐ RECOMMENDED
**Accuracy:** 89.5% (34/38 correct)  
**Confidence:** 98.4% ⭐⭐⭐⭐⭐  
**Speed:** 2.15ms  
**Size:** 105.8 KB

**Why It's Better:**
- **41% more accurate** than Production Logistic (89.5% vs 63.2%)
- **Higher confidence** (98.4% vs 82.3%)
- **Faster** (2.15ms vs 2.89ms)
- **Smaller** (106KB vs 392KB)

**Sample Results:**
```
[OK] paid for uber ride to airport      -> Transportation (99.9%)
[OK] taxi fare from home to office      -> Transportation (99.9%)
[OK] bus ticket for monthly pass        -> Transportation (99.9%)
[OK] subway metro card recharge         -> Transportation (99.9%)
[OK] parking fee at shopping mall       -> Transportation (99.9%)
[OK] gas station fuel refill            -> Transportation (99.9%)
[??] car maintenance and oil change     -> Healthcare (99.9%) ❌
[OK] flight ticket to new york          -> Transportation (99.9%)
[OK] dinner at pizza hut restaurant     -> Food & Dining (99.9%)
[OK] starbucks coffee and pastry        -> Food & Dining (99.9%)
```

**Much better transportation detection!**

#### Validation - Naive Bayes (Rank #3)
**Accuracy:** 89.5% (34/38 correct)  
**Confidence:** 96.4%  
**Speed:** 2.26ms  
**Size:** 210.5 KB

**Equal accuracy to Logistic, slightly lower confidence**

#### Validation - Linear SVM (Rank #1)
**Accuracy:** 92.1% (35/38 correct) ⭐ HIGHEST  
**Confidence:** 0.0% ⚠️ (SVM metric issue, not actual)  
**Speed:** 1.50ms ⭐ FASTEST  
**Size:** 105.7 KB

**Highest accuracy but confidence metric unreliable**

---

## 🎯 WHY PRODUCTION MODELS PERFORM POORLY ON ENGLISH

### Root Cause Analysis

1. **Dataset Issue:**
   - Production trained on HuggingFace full dataset (210MB)
   - That dataset appears to have:
     - Heavy code-switching focus
     - Different category mappings
     - Different transportation vocabulary
     - Poor English-only representation

2. **Category Confusion:**
   - Production models confuse Transportation with:
     - Shopping (taxi, flight)
     - Utilities (parking, gas)
     - Healthcare (car maintenance)
   - Shows poor category boundaries

3. **Training Distribution:**
   - Validation models trained on 1M balanced dataset
   - Production trained on imbalanced HuggingFace dataset
   - Better training data = better performance

---

## 📈 HEAD-TO-HEAD COMPARISON

### Logistic Regression: Validation vs Production

| Metric | Validation (1M) | Production (Full) | Winner |
|--------|----------------|-------------------|---------|
| **English Accuracy** | **89.5%** | 63.2% | ✅ Validation (+41%) |
| **Confidence** | **98.4%** | 82.3% | ✅ Validation (+20%) |
| **Speed** | **2.15ms** | 2.89ms | ✅ Validation (+34% faster) |
| **Size** | **105.8KB** | 391.6KB | ✅ Validation (73% smaller) |

**Validation wins on ALL metrics!**

### Naive Bayes: Validation vs Production

| Metric | Validation (1M) | Production (Full) | Winner |
|--------|----------------|-------------------|---------|
| **English Accuracy** | **89.5%** | 68.4% | ✅ Validation (+31%) |
| **Confidence** | **96.4%** | 74.5% | ✅ Validation (+29%) |
| **Speed** | **2.26ms** | 2.58ms | ✅ Validation (+14% faster) |
| **Size** | **210.5KB** | 782.2KB | ✅ Validation (73% smaller) |

**Validation wins on ALL metrics again!**

---

## 🏆 FINAL VERDICT

### **For English Text:**

**BEST MODEL: Validation Logistic Regression** ⭐⭐⭐⭐⭐

**Why:**
- ✅ 89.5% accuracy (vs Production 63.2%)
- ✅ 98.4% confidence (highest with real confidence metric)
- ✅ 2.15ms speed (fast)
- ✅ 106KB size (small)
- ✅ Excellent transportation detection
- ✅ Handles all English categories well

**Alternative: Validation Linear SVM**
- ✅ Slightly higher accuracy (92.1%)
- ✅ Faster (1.50ms)
- ⚠️ Confidence metric unreliable (0%)
- Use if you don't need confidence scores

---

## 🚫 PRODUCTION MODELS: NOT RECOMMENDED

**Production models rank 8th, 9th, 10th out of 10 models on English text.**

### Issues:
❌ 47-68% accuracy (vs Validation 89-92%)  
❌ Poor transportation detection  
❌ Larger file sizes (2-3x)  
❌ Slower inference  
❌ Trained on wrong dataset  

### Conclusion:
**Production models are NOT best on English. They're actually the WORST.**

---

## 📋 RECOMMENDATION FOR API

### Single Model Deployment (BEST)

**Use:** `validation_models/logistic_regression.pkl`

**Performance:**
- English: 89.5% accuracy, 98.4% confidence
- Arabic: 92.0% confidence (from previous testing)
- Code-Switched: 99.7% confidence (from previous testing)
- Average: 97.2% confidence across all languages

**Files:**
```
validation_models/
├── logistic_regression.pkl (106 KB)
├── tfidf_vectorizer.pkl (80 KB)
└── label_encoder.pkl (0.6 KB)
Total: 187 KB
```

**Why:**
- ✅ Best balanced performance across ALL languages
- ✅ High confidence scores (useful for API)
- ✅ Fast (2.15ms)
- ✅ Small (fits in serverless functions)
- ✅ One model = simpler deployment

---

## 🔍 TESTING DETAILS

### Test Samples (38 total)

**Categories tested:**
- Transportation (8 samples)
- Food & Dining (7 samples)
- Shopping (5 samples)
- Utilities & Bills (5 samples)
- Entertainment (5 samples)
- Income (4 samples)
- Healthcare (4 samples)

**All samples are pure English with common transaction patterns.**

---

**Analysis Date:** December 7, 2026  
**Conclusion:** Validation models significantly outperform Production models on English text.  
**Recommendation:** Use `validation_models/logistic_regression.pkl` for all deployments.
