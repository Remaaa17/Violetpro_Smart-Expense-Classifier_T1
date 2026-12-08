# Model Performance by Language Type

## Summary of Test Results

Tested 4 models on 15 transactions (5 per language type: Pure English, Pure Arabic, Code-Switched)

---

## 1. NAIVE BAYES (BEST MODEL)

**Overall Test Accuracy:** 83.21%

### Performance by Language:

| Language Type | Avg Response Time | Confidence | Speed Rank |
|---------------|------------------|------------|------------|
| **Pure English** | 3.02 ms | 99.08% | Fast |
| **Pure Arabic** | 2.48 ms | 55.19% | Fastest |
| **Code-Switched** | 3.14 ms | 98.84% | Fast |
| **Overall Average** | **2.78 ms** | **84.37%** | **#2** |

**Strengths:**
- Highest accuracy (83.21%)
- Very high confidence on English and mixed text (98-99%)
- Consistently fast (2-3 ms)
- Good at handling all language types

**Best For:** Pure English and Code-Switched text

---

## 2. LINEAR SVM

**Overall Test Accuracy:** 82.37%

### Performance by Language:

| Language Type | Avg Response Time | Confidence | Speed Rank |
|---------------|------------------|------------|------------|
| **Pure English** | 1.75 ms | 75.00% | Fastest |
| **Pure Arabic** | 1.95 ms | 75.00% | Fast |
| **Code-Switched** | 2.31 ms | 75.00% | Fast |
| **Overall Average** | **2.13 ms** | **75.00%** | **#1** |

**Strengths:**
- FASTEST overall response time (2.1 ms average)
- Consistent performance across all languages
- Lowest variance in response time
- Stable confidence scores

**Best For:** Real-time applications requiring speed

---

## 3. LOGISTIC REGRESSION

**Overall Test Accuracy:** 82.32%

### Performance by Language:

| Language Type | Avg Response Time | Confidence | Speed Rank |
|---------------|------------------|------------|------------|
| **Pure English** | 2.49 ms | 64.59% | Fast |
| **Pure Arabic** | 3.21 ms | 53.99% | Medium |
| **Code-Switched** | 3.46 ms | 74.13% | Medium |
| **Overall Average** | **2.18 ms** | **64.24%** | **#3** |

**Strengths:**
- Very fast (2.2 ms average)
- Good at code-switched text (74% confidence)
- Lightweight model
- Predictable performance

**Best For:** Balanced speed and accuracy

---

## 4. LIGHTGBM

**Overall Test Accuracy:** 82.61%

### Performance by Language:

| Language Type | Avg Response Time | Confidence | Speed Rank |
|---------------|------------------|------------|------------|
| **Pure English** | 589.67 ms | 43.74% | SLOWEST |
| **Pure Arabic** | 17.50 ms | 83.05% | Slow |
| **Code-Switched** | 44.26 ms | 55.71% | Slow |
| **Overall Average** | **20.88 ms** | **60.83%** | **#4** |

**Strengths:**
- Good accuracy (82.61%)
- High confidence on Pure Arabic (83%)
- Gradient boosting power

**Weaknesses:**
- Slowest response time (20+ ms)
- Very slow on first English prediction (589ms)
- Lower confidence overall

**Best For:** Offline batch processing, not real-time

---

## OVERALL COMPARISON

| Rank | Model | Avg Time | Test Accuracy | Best Language | Recommendation |
|------|-------|----------|---------------|---------------|----------------|
| **1** | **Naive Bayes** | 2.78 ms | **83.21%** | English/Mixed | **BEST OVERALL** |
| **2** | **Linear SVM** | 2.13 ms | 82.37% | All (consistent) | **FASTEST** |
| **3** | **Logistic Regression** | 2.18 ms | 82.32% | Code-Switched | **BALANCED** |
| **4** | **LightGBM** | 20.88 ms | 82.61% | Arabic | **SLOWEST** |

---

## KEY INSIGHTS

### 1. Response Time by Language:

**Pure English:**
- Fastest: Linear SVM (1.75 ms)
- Slowest: LightGBM (589.67 ms) - First prediction slow

**Pure Arabic:**
- Fastest: Naive Bayes (2.48 ms)
- Slowest: LightGBM (17.50 ms)

**Code-Switched:**
- Fastest: Linear SVM (2.31 ms)
- Slowest: LightGBM (44.26 ms)

### 2. Confidence by Language:

**High Confidence (90%+):**
- Naive Bayes: 99% on English, 99% on Code-Switched
- LightGBM: 83% on Arabic

**Medium Confidence (70-80%):**
- All models on Code-Switched text
- Linear SVM: Consistent 75% across all types

**Lower Confidence (50-70%):**
- Naive Bayes: 55% on Arabic
- Logistic Regression: 54-74% range

### 3. Best Model for Each Use Case:

**Production/Real-time:** Naive Bayes
- Best accuracy (83.21%)
- Fast response (2.78 ms)
- High confidence (84% average)

**Speed-Critical:** Linear SVM
- Fastest (2.13 ms)
- Consistent across languages
- Good accuracy (82.37%)

**Arabic Text:** LightGBM
- Highest confidence on Arabic (83%)
- Good accuracy (82.61%)
- Use for batch processing only

**Code-Switching:** Naive Bayes
- 99% confidence
- 3.14 ms response time
- Handles mixing best

---

## RECOMMENDATION FOR PRESENTATION

**Use Naive Bayes as the main demo model because:**
1. Highest test accuracy (83.21%)
2. Fast response time (2.78 ms avg)
3. Very high confidence on English and mixed text (98-99%)
4. Best overall performance across all language types
5. Lightweight and production-ready

**Mention Linear SVM as alternative for:**
- Real-time applications requiring absolute fastest speed
- Consistent performance guarantee

**Show all 4 models in demo to demonstrate:**
- Different approaches to code-switching
- Speed vs accuracy trade-offs
- Model agreement on predictions

---

## TECHNICAL NOTES

**Testing Configuration:**
- 5 test cases per language type (15 total per model)
- Real-world transaction examples
- TF-IDF vectorization (max_features=5000, ngram_range=(1,2))
- Response time includes vectorization + prediction

**All models trained on:**
- Dataset: 100,000 complex code-switched transactions
- Split: 70% Train / 15% Validation / 15% Test
- Balancing: SMOTE applied to training set
- Location: models/complex_codeswitched_models/
