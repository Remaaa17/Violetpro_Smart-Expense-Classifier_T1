# Model Saving Configuration

## Current Configuration: Save Models >90% Accuracy

The notebook `05_Advanced_Full_Dataset_Pipeline.ipynb` is configured to automatically save only models that achieve **greater than 90% accuracy**.

## What Changed

### Previous Configuration:
- Saved models within 1% of best accuracy
- Logic: `results_df[results_df['Accuracy'] >= (best_accuracy - 0.01)]`
- Typically saved 8-10 models

### New Configuration:
- Saves models with accuracy >= 90%
- Logic: `results_df[results_df['Accuracy'] >= 0.90]`
- Only saves high-performing models

## Code Location

File: `notebooks/05_Advanced_Full_Dataset_Pipeline.ipynb`
Section: "9. Save Competitive Models"

```python
# Determine best model and accuracy threshold
best_accuracy = results_df['Accuracy'].max()
accuracy_threshold = 0.90  # Save models with >90% accuracy

# Filter models with >90% accuracy
competitive_models = results_df[results_df['Accuracy'] >= accuracy_threshold]
```

## Expected Results (Based on Previous Run)

Based on your previous results, these models achieved >90% accuracy:

| Model | Accuracy | Expected to be Saved? |
|-------|----------|----------------------|
| Linear SVM | 98.43% | YES |
| Voting Classifier | 98.42% | YES |
| Logistic Regression | 98.41% | YES |
| Soft Voting Classifier | 98.38% | YES |
| Naive Bayes | 98.23% | YES |
| LightGBM | 98.17% | YES |
| XGBoost | 98.13% | YES |
| Gradient Boosting | 98.11% | YES |
| CatBoost | 62.92% | NO |
| Random Forest | 60.99% | NO |
| Bagging Classifier | 27.74% | NO |
| AdaBoost | 22.58% | NO |

**Total models to be saved: 8 models** (all with >90% accuracy)

## What Gets Saved

For each model with >90% accuracy, the notebook saves:

1. **Model file**: `../models/full_dataset_{model_name}.joblib`
   - Example: `../models/full_dataset_linear_svm.joblib`

2. **TF-IDF Vectorizer**: `../models/full_dataset_tfidf_vectorizer.joblib`
   - Shared across all models

3. **Label Encoder**: `../models/full_dataset_label_encoder.joblib`
   - Shared across all models

## Output Information

When models are saved, the notebook displays:

```
================================================================================
SAVING HIGH-PERFORMING MODELS (>90% Accuracy)
================================================================================

Best accuracy: 98.4326%
Saving models with accuracy >= 90%

Competitive models (8):
                Model  Accuracy  F1-Score
            Linear SVM  0.984326  0.984324
     Voting Classifier  0.984204  0.984214
   Logistic Regression  0.984103  0.984128
Soft Voting Classifier  0.983836  0.983903
           Naive Bayes  0.982272  0.982386
              LightGBM  0.981677  0.981684
               XGBoost  0.981280  0.981282
     Gradient Boosting  0.981064  0.981000

Saved: Linear SVM
  Path: ../models/full_dataset_linear_svm.joblib
  Accuracy: 98.4326%
  F1-Score: 98.4324%

[... repeats for each model ...]

Total models saved: 8
```

## How to Change the Threshold

To save models with a different accuracy threshold, modify line in Section 9:

```python
# Change 0.90 to your desired threshold
accuracy_threshold = 0.90  # Current: saves models with >90% accuracy

# Examples:
# accuracy_threshold = 0.95  # Save only models >95%
# accuracy_threshold = 0.85  # Save models >85%
# accuracy_threshold = 0.80  # Save models >80%
```

## Alternative: Save Top N Models

If you want to save only the top N models regardless of accuracy:

```python
# Instead of accuracy threshold, use:
top_n = 5  # Save top 5 models
competitive_models = results_df.head(top_n)
```

## Benefits of Current Configuration

1. **Storage Efficiency**: Only saves high-quality models
2. **Clear Performance Bar**: All saved models meet minimum 90% accuracy
3. **Deployment Ready**: Any saved model is production-ready
4. **Automatic Filtering**: No manual selection needed

## Expected File Sizes

Based on 4.5M dataset and 5000 TF-IDF features:

- Each model file: ~5-50 MB (depends on model type)
- TF-IDF Vectorizer: ~40 MB
- Label Encoder: <1 MB

**Total storage for 8 models: ~200-400 MB**

## Time Estimate (Current Run)

- Gradient Boosting is almost done: ~10-30 minutes remaining
- After it completes, models will be automatically saved
- Saving process: ~2-5 minutes
- Expected completion: around **12:00-12:30 AM**
