# Complex Code-Switched Models

Models trained on `complex_codeswitched_100k.csv` dataset with Train/Validation/Test split validation approach.

## Training Details

**Dataset:** 100,000 complex code-switched transactions  
**Languages:** Heavy Arabic-English code-switching with spelling variations  
**Training Date:** December 3, 2026  
**Training Script:** `scripts/train_complex_codeswitched_models.py`

## Data Split

- **Training:** 70% (70,000 samples) → SMOTE balanced to 138,439 samples
- **Validation:** 15% (15,000 samples)
- **Test:** 15% (15,000 samples)

## Models

| Model | Test Accuracy | Validation Accuracy | Training Time |
|-------|--------------|-------------------|---------------|
| **Naive Bayes** | **83.21%** | **82.71%** | 0.12s |
| LightGBM | 82.61% | 82.09% | 36.26s |
| Random Forest | 82.52% | 81.89% | 31.60s |
| Linear SVM | 82.37% | 81.73% | 91.52s |
| Logistic Regression | 82.32% | 81.73% | 6.11s |

## Best Model

**Naive Bayes** achieves the best test accuracy (83.21%) with fastest training time (0.12s).

## Categories

7 expense categories:
- Food & Dining
- Shopping & Retail
- Transportation
- Utilities & Services
- Entertainment & Recreation
- Healthcare & Medical
- Income

## Files

```
models/complex_codeswitched_models/
├── logistic_regression.pkl    (50 KB)
├── naive_bayes.pkl           (100 KB)
├── linear_svm.pkl             (50 KB)
├── random_forest.pkl        (6.7 MB)
├── lightgbm.pkl             (2.5 MB)
├── tfidf_vectorizer.pkl       (38 KB)
└── label_encoder.pkl        (0.6 KB)
```

## Usage

```python
import joblib

# Load model and vectorizer
model = joblib.load('models/complex_codeswitched_models/naive_bayes.pkl')
tfidf = joblib.load('models/complex_codeswitched_models/tfidf_vectorizer.pkl')
le = joblib.load('models/complex_codeswitched_models/label_encoder.pkl')

# Predict
text = "اشتريت coffee من starbucks"
X = tfidf.transform([text])
prediction = model.predict(X)[0]
category = le.inverse_transform([prediction])[0]
print(f"Category: {category}")
```

## Training Configuration

- **TF-IDF:** max_features=5000, ngram_range=(1,2), min_df=2, max_df=0.95
- **SMOTE:** Balanced all categories to majority class size
- **Random State:** 42 (reproducible results)
- **Validation Threshold:** Models saved if validation accuracy >= 80%

## Reports

- **Comparison Chart:** `reports/complex_codeswitched_results/figures/model_comparison.png`
- **CSV Results:** `reports/complex_codeswitched_results/model_comparison.csv`

## Notebook Reference

Based on training logic from:  
`notebooks/08_Validation_Gradio_Pipeline_Fixed.ipynb`
