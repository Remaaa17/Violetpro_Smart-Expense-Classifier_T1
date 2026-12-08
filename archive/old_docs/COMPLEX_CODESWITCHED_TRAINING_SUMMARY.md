# Complex Code-Switched Model Training Summary

## Overview

Created a Python script to train ML models on the complex code-switched dataset using the same validation approach from notebook 08.

## What Was Created

### 1. Training Script
**File:** `scripts/train_complex_codeswitched_models.py`

**Features:**
- Train/Validation/Test split (70%/15%/15%)
- SMOTE balancing on training set
- 5 ML models (Logistic Regression, Naive Bayes, Linear SVM, Random Forest, LightGBM)
- Automated model saving (only models with validation >= 80%)
- Comparison charts generation
- Comprehensive logging

### 2. Saved Models
**Location:** `models/complex_codeswitched_models/`

**Files:**
```
models/complex_codeswitched_models/
├── logistic_regression.pkl    - Logistic Regression model (50 KB)
├── naive_bayes.pkl           - Naive Bayes model (100 KB) [BEST]
├── linear_svm.pkl             - Linear SVM model (50 KB)
├── random_forest.pkl         - Random Forest model (6.7 MB)
├── lightgbm.pkl              - LightGBM model (2.5 MB)
├── tfidf_vectorizer.pkl      - TF-IDF vectorizer (38 KB)
├── label_encoder.pkl         - Label encoder (0.6 KB)
└── README.md                 - Model documentation
```

### 3. Reports
**Location:** `reports/complex_codeswitched_results/`

**Files:**
- `model_comparison.csv` - Detailed metrics for all models
- `figures/model_comparison.png` - Visual comparison chart

## Training Results

### Dataset Statistics
- **Total Samples:** 100,000 transactions
- **Languages:** Complex Arabic-English code-switching
- **Categories:** 7 expense categories

### Data Distribution
| Category | Count |
|----------|-------|
| Food & Dining | 28,253 |
| Shopping & Retail | 21,892 |
| Transportation | 15,980 |
| Utilities & Services | 14,018 |
| Entertainment & Recreation | 10,974 |
| Healthcare & Medical | 5,971 |
| Income | 2,912 |

### Model Performance

| Model | Test Acc | Val Acc | Train Time | Overfitting |
|-------|----------|---------|------------|-------------|
| **Naive Bayes** | **83.21%** | **82.71%** | **0.12s** | **0.22%** |
| LightGBM | 82.61% | 82.09% | 36.26s | 1.74% |
| Random Forest | 82.52% | 81.89% | 31.60s | 1.95% |
| Linear SVM | 82.37% | 81.73% | 91.52s | 1.81% |
| Logistic Regression | 82.32% | 81.73% | 6.11s | 1.79% |

### Key Findings

**Best Model:** Naive Bayes
- Highest test accuracy: 83.21%
- Highest validation accuracy: 82.71%
- Fastest training: 0.12 seconds
- Lowest overfitting: 0.22%

**Average Performance:**
- Mean test accuracy: 82.61%
- All models saved: 5/5 (all exceeded 80% validation threshold)

## Training Time

- **Total Training:** 217.31 seconds (3.6 minutes)
- **Breakdown:**
  - Data loading & preprocessing: ~5s
  - TF-IDF vectorization: ~2s
  - SMOTE balancing: ~3s
  - Model training: ~207s
    - Naive Bayes: 0.12s (fastest)
    - Logistic Regression: 6.11s
    - Random Forest: 31.60s
    - LightGBM: 36.26s
    - Linear SVM: 91.52s (slowest)

## Technical Details

### Training Configuration
```python
# TF-IDF Settings
max_features=5000
ngram_range=(1, 2)
min_df=2
max_df=0.95

# Data Split
train_size=0.70  # 70,000 samples
validation_size=0.15  # 15,000 samples
test_size=0.15  # 15,000 samples

# SMOTE Balancing
sampling_strategy='auto'
k_neighbors=5
# Result: 70,000 → 138,439 samples (balanced)
```

### Model Hyperparameters
- **Logistic Regression:** max_iter=1000
- **Naive Bayes:** Default (MultinomialNB)
- **Linear SVM:** max_iter=1000
- **Random Forest:** n_estimators=100, n_jobs=-1
- **LightGBM:** n_estimators=100, verbose=-1

## Usage Example

```python
import joblib

# Load best model (Naive Bayes)
model = joblib.load('models/complex_codeswitched_models/naive_bayes.pkl')
tfidf = joblib.load('models/complex_codeswitched_models/tfidf_vectorizer.pkl')
le = joblib.load('models/complex_codeswitched_models/label_encoder.pkl')

# Example predictions
test_cases = [
    "اشتريت coffee من Starbucks",
    "دفعت rent للشقة",
    "bought grocries من السوبرماركت",
    "paid for electrcity bil"
]

for text in test_cases:
    X = tfidf.transform([text])
    prediction = model.predict(X)[0]
    probability = model.predict_proba(X)[0].max()
    category = le.inverse_transform([prediction])[0]
    print(f"Text: {text}")
    print(f"Category: {category} ({probability*100:.1f}% confidence)\n")
```

## Comparison with Other Model Folders

| Folder | Dataset | Purpose | Best Accuracy |
|--------|---------|---------|---------------|
| `validation_models/` | complex_codeswitched_100k | Original notebook 08 | 82.71% (val) |
| `complex_codeswitched_models/` | complex_codeswitched_100k | Separate training run | **83.21%** (test) |
| `production/` | Full dataset | Dashboard v3 | 98.41% |
| `mixed_models/` | Mixed 50k | Mixed language | ~95% |
| `arabic_models/` | Arabic only | Arabic-specific | ~97% |

## How to Retrain

```bash
cd Smart-Expense-Classifier
python scripts/train_complex_codeswitched_models.py
```

**Output:**
- Models → `models/complex_codeswitched_models/`
- Reports → `reports/complex_codeswitched_results/`
- Charts → `reports/complex_codeswitched_results/figures/`

## Next Steps

1. **Integration:** Add these models to Dashboard v3 as "Complex Code-Switched" model option
2. **Testing:** Compare performance on real-world mixed-language transactions
3. **Optimization:** Fine-tune hyperparameters for LightGBM and Random Forest
4. **Deployment:** Package best model (Naive Bayes) for production use

## Notes

- Script automatically handles column name differences (`transaction_description` vs `narration`)
- Emojis removed from print statements to avoid Windows console encoding issues
- All models saved with validation accuracy >= 80%
- Random state = 42 ensures reproducible results
- SMOTE applied only to training set (validation/test remain unchanged)

## Files Created

1. `scripts/train_complex_codeswitched_models.py` - Training script
2. `models/complex_codeswitched_models/*.pkl` - 7 saved models
3. `models/complex_codeswitched_models/README.md` - Model documentation
4. `reports/complex_codeswitched_results/model_comparison.csv` - Results
5. `reports/complex_codeswitched_results/figures/model_comparison.png` - Chart
6. `COMPLEX_CODESWITCHED_TRAINING_SUMMARY.md` - This file

---

**Training Completed:** December 3, 2026, 1:00 PM  
**Total Time:** 3.6 minutes  
**Models Saved:** 5/5 ✓  
**Status:** Ready for use
