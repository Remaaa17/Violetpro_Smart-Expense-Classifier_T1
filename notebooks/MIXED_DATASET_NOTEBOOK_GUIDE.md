# Mixed Arabic-English ML Pipeline Notebook Guide

## 📓 Notebook: `06_Mixed_Arabic_English_ML_Pipeline.ipynb`

### Overview
Comprehensive machine learning pipeline for training and evaluating models on the 1M mixed Arabic-English transaction dataset.

---

## 🎯 Notebook Features

### 1. **Complete ML Pipeline**
- Load and explore 1M record dataset
- Text preprocessing (multilingual support)
- TF-IDF feature extraction
- Train-test split (stratified)
- Model training and evaluation

### 2. **12 Machine Learning Models**
Based on your production pipeline (`05_Advanced_Full_Dataset_Pipeline.ipynb`):

| # | Model | Category |
|---|-------|----------|
| 1 | Logistic Regression (Optimized) | Traditional ML |
| 2 | Naive Bayes | Traditional ML |
| 3 | Linear SVM | Traditional ML |
| 4 | Random Forest | Ensemble |
| 5 | Gradient Boosting | Boosting |
| 6 | XGBoost | Boosting |
| 7 | LightGBM | Boosting |
| 8 | CatBoost | Boosting |
| 9 | AdaBoost | Boosting |
| 10 | Voting Classifier (Hard) | Ensemble |
| 11 | Soft Voting Classifier | Ensemble |
| 12 | Bagging Classifier | Ensemble |

### 3. **Automatic Model Selection**
- **Saves only models with accuracy ≥ 90%**
- Tracks training time and response time
- Considers performance trade-offs

### 4. **Performance Tracking**
For each model, tracks:
- ✅ **Accuracy** (primary metric)
- ✅ **Precision, Recall, F1-Score**
- ✅ **Training Time** (formatted: 1.26s, 1.41m, 3.84h)
- ✅ **Response Time** (milliseconds per prediction)
- ✅ **Throughput** (predictions per second)

### 5. **Comprehensive Outputs**
- **CSV Report:** `reports/mixed_dataset/mixed_model_comparison.csv`
- **Saved Models:** `models/mixed_models/filtered/` (only >90% accuracy)
- **Visualizations:**
  - Category distribution
  - Accuracy comparison chart
  - Training time comparison chart

---

## 🚀 Quick Start

### Step 1: Open Notebook
```bash
cd C:\Users\Cairo Lap\violetpro_Internship\Smart-Expense-Classifier
jupyter notebook notebooks/06_Mixed_Arabic_English_ML_Pipeline.ipynb
```

### Step 2: Run All Cells
- Click **Cell > Run All**
- Or use keyboard shortcut: **Shift + Enter** for each cell

### Step 3: Monitor Progress
Watch for these key outputs:
```
✅ All libraries imported successfully!
📂 Loading mixed Arabic-English dataset...
✅ Dataset loaded in X seconds
🚀 Training: Logistic Regression
✅ Training completed!
   Accuracy: 98.41%
   💾 Saving model (accuracy >= 90%)...
```

### Step 4: Check Results
After completion:
```
📊 COMPLETE RESULTS - ALL MODELS
✅ Models with Accuracy >= 90%: X
🏆 Top 3 Models:
   1. Logistic Regression: 98.41%
   2. Naive Bayes: 98.23%
   3. LightGBM: 98.17%
```

---

## 📊 Expected Results (Estimates)

### Training Time (1M records)
| Model | Estimated Time | Likely Accuracy |
|-------|----------------|-----------------|
| Logistic Regression | ~2-3 minutes | 95-98% |
| Naive Bayes | ~30 seconds | 94-97% |
| Linear SVM | ~3-5 minutes | 95-98% |
| LightGBM | ~1-2 minutes | 95-98% |
| Gradient Boosting | ~30+ minutes | 94-97% |
| Random Forest | ~5-10 minutes | 85-92% |
| Voting Classifiers | ~5-10 minutes | 95-98% |

### Models Expected to Save (>90%)
Likely candidates:
- ✅ Logistic Regression
- ✅ Naive Bayes  
- ✅ Linear SVM
- ✅ LightGBM
- ✅ XGBoost
- ✅ Voting Classifiers

May not reach 90%:
- ⚠️ Random Forest (ensemble trees struggle with TF-IDF sparse data)
- ⚠️ CatBoost (may need tuning)
- ⚠️ AdaBoost (weak base learners)
- ⚠️ Bagging Classifier

---

## 📂 Output Structure

After running the notebook:

```
Smart-Expense-Classifier/
├── models/
│   └── mixed_models/
│       ├── mixed_tfidf_vectorizer.joblib         ✅ Always saved
│       ├── mixed_label_encoder.joblib            ✅ Always saved
│       └── filtered/
│           ├── mixed_logistic_regression.joblib  ✅ If >90%
│           ├── mixed_naive_bayes.joblib          ✅ If >90%
│           ├── mixed_linear_svm.joblib           ✅ If >90%
│           ├── mixed_lightgbm.joblib             ✅ If >90%
│           └── ...                               (other >90% models)
│
└── reports/
    └── mixed_dataset/
        ├── mixed_model_comparison.csv            ✅ All models
        └── figures/
            ├── category_distribution.png
            ├── accuracy_comparison.png
            └── training_time_comparison.png
```

---

## 🎓 Usage Tips

### 1. **Monitor Memory Usage**
1M records requires ~1-2GB RAM. If running out of memory:
```python
# In cell 2, modify to use 50K dataset instead:
df = pd.read_csv('../data/raw/mixed_arabic_english_50k.csv')
```

### 2. **Skip Slow Models**
To save time, comment out slow models:
```python
# Skip Gradient Boosting (30+ minutes)
# result = evaluate_model('Gradient Boosting', model, ...)
```

### 3. **Quick Test Run**
Use 50K dataset first to validate pipeline (~5-10 minutes total):
```python
df = pd.read_csv('../data/raw/mixed_arabic_english_50k.csv')
```

Then run full 1M dataset overnight.

### 4. **Parallel Execution**
Most models use `n_jobs=-1` for parallel processing. Ensure you have:
- Multi-core CPU for faster training
- Sufficient RAM (2GB+ recommended)

---

## 🔍 Key Sections Explained

### Section 2: Load Dataset
- Loads 1M mixed Arabic-English transactions
- Shows dataset shape, columns, memory usage
- Displays sample records

### Section 3: EDA
- Category distribution (imbalanced by design)
- Language analysis (Arabic vs English)
- Country and currency distribution
- Visualizations

### Section 4: Preprocessing
- Lowercase conversion
- Extra space removal
- Repeated character reduction
- Preserves Arabic characters

### Section 5: TF-IDF Vectorization
- 5000 max features
- 1-2 word n-grams
- Multilingual support (works for Arabic + English)
- Label encoding for categories

### Section 7: Model Training
- Each model in separate cell
- Performance tracking for each
- Automatic saving if >90%
- Progress indicators

### Section 8: Results Summary
- Sorted by accuracy
- Filtered by 90% threshold
- Complete comparison table

### Section 10: Visualizations
- Bar charts for accuracy
- Training time comparison
- Publication-ready figures

---

## ⚠️ Troubleshooting

### Issue: "Memory Error"
**Solution:** Use 50K dataset or increase system RAM

### Issue: "XGBoost/LightGBM/CatBoost not found"
**Solution:** Notebook auto-installs, or manually run:
```bash
pip install xgboost lightgbm catboost
```

### Issue: "Training too slow"
**Solution:** 
- Use 50K dataset for testing
- Skip Gradient Boosting
- Reduce n_estimators

### Issue: "Arabic text displays as boxes"
**Solution:** Ensure UTF-8 encoding:
```python
df = pd.read_csv('...', encoding='utf-8')
```

---

## 📈 Expected Timeline

### Full 1M Dataset (Estimated)
- Data Loading: 10-30 seconds
- Preprocessing: 1-2 minutes
- TF-IDF: 2-3 minutes
- Model Training (all 12): 45-90 minutes
- **Total: ~1-2 hours**

### 50K Dataset (Quick Test)
- Data Loading: 1-2 seconds
- Preprocessing: 5-10 seconds
- TF-IDF: 10-20 seconds
- Model Training: 5-10 minutes
- **Total: ~10-15 minutes**

---

## 🎯 Success Criteria

After running, you should have:
- ✅ CSV report with all 12 model results
- ✅ 3-6 saved models (accuracy >90%)
- ✅ Vectorizer and encoder saved
- ✅ 3 visualization files
- ✅ Clear recommendation for best model

---

## 📚 Next Steps

After completing this notebook:

1. **Review Results**
   - Check `mixed_model_comparison.csv`
   - Identify top 3 models

2. **Deploy Best Model**
   - Use saved models in `models/mixed_models/filtered/`
   - Load vectorizer and encoder
   - Integrate into Streamlit app

3. **Compare with English-Only**
   - Run notebook `05_Advanced_Full_Dataset_Pipeline.ipynb`
   - Compare multilingual vs English performance

4. **Fine-Tune Top Models**
   - Hyperparameter optimization on top performers
   - Cross-validation for robustness

---

## 👥 Credits

**Project:** Smart Expense Classifier  
**Developer:** Reem Osama  
**Organization:** VioletPro Internship  
**Dataset:** 1M Mixed Arabic-English Transactions  
**Pipeline:** Based on `05_Advanced_Full_Dataset_Pipeline.ipynb`

---

**🚀 Ready to train your multilingual models!**
