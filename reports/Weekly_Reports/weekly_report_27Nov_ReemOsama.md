# Weekly Report - November 27, 2026
**Intern:** Reem Osama  
**Project:** Smart Expense Classifier - Multilingual ML Pipeline  
**Supervisor:** VioletPro Team  
**Report Period:** November 20-27, 2026

---

## Executive Summary

This week focused on developing multilingual transaction classification capabilities with code-switched Arabic-English text. Key achievements include training 12 ML models on English dataset, building interactive Streamlit dashboards, generating complex multilingual datasets, and implementing SMOTE-based class balancing for improved model performance.

---

## 1. This Week's Accomplishments

### 1.1 Model Training & Evaluation (English Dataset)

**Dataset:** 380K English transaction records

**Models Trained:** 12 machine learning models
- Logistic Regression
- Naive Bayes
- Linear SVM
- Random Forest
- Gradient Boosting
- AdaBoost
- Bagging Classifier
- Voting Classifier (Soft & Hard)
- XGBoost
- LightGBM
- CatBoost

**Top 3 Models Selected:**
| Model | Accuracy | Training Time | Response Time |
|-------|----------|---------------|---------------|
| Logistic Regression | 98.41% | Fast | 0.02ms |
| Naive Bayes | 98.23% | Very Fast | 0.01ms |
| LightGBM | 98.17% | Moderate | 0.03ms |

**Selection Criteria:**
- Accuracy > 98%
- Fast training time (< 10 minutes)
- Low response time (< 1ms per prediction)

### 1.2 Storage Optimization

**Before Optimization:**
- 12 models saved regardless of performance
- Total size: 450MB
- Included low-performing models (<90% accuracy)

**After Optimization:**
- Filter: Save only models with accuracy ≥ 90%
- Removed 383MB of low-performing models
- Organized directory: `models/filtered/`
- Kept 8 high-performing models

### 1.3 Dashboard Development

**Version 1 (fintech_app.py):**
- Single best model classifier
- Real-time transaction prediction
- Category distribution visualization
- Confidence scores display
- Port: 8501

**Version 2 (fintech_app_v2.py):**
- Top 3 models comparison
- Side-by-side accuracy charts
- Color-coded performance metrics:
  - Green: >95% accuracy
  - Blue: 85-95% accuracy
  - Orange: 70-85% accuracy
  - Red: <70% accuracy
- Training time comparison
- Professional UI (removed AI-generated styling)
- Port: 8503

**Features:**
- Interactive prediction interface
- Random transaction generator
- Real-time classification
- Model performance metrics
- Category-wise statistics

### 1.4 Multilingual Dataset Generation

#### Dataset 1: Mixed Arabic-English (1M records)
**File:** `data/raw/mixed_arabic_english_1M.csv` (51.78 MB)

**Composition:**
- 40% Pure English
- 25% Pure Arabic
- 35% Code-switched (natural mixing)

**Examples:**
- "دفعت فلوس ل Uber ride"
- "اشتريت laptop من Amazon"
- "دفعت electricity bill الشهر ده"

#### Dataset 2: Fully Code-Switched (50K records)
**File:** `data/raw/codeswitched_50k.csv` (5.32 MB)

**Features:**
- 100% code-switched text
- Longer sentences (avg 65 characters)
- Balanced classes (14.3% each)
- Natural conversational language

**Examples:**
- "انا امبارح رحت McDonald's واشتريت Big Mac meal مع fries و Coke الكبير"
- "دفعت الصبح في Starbucks حوالي 150 جنيه عشان cappuccino و croissant"

#### Dataset 3: Complex Challenging (100K records)
**File:** `data/raw/complex_codeswitched_100k.csv` (9.13 MB)

**Complexity Features:**
- 20% ambiguous templates (harder to classify)
- 15% noise and typos
- Overlapping patterns across categories
- Realistic imbalance (Food 28%, Income 3%)

**Purpose:** Test model robustness and prevent overfitting

### 1.5 Class Balancing Implementation

**Challenge:** Imbalanced dataset causing bias toward majority classes

**Solution:** SMOTE (Synthetic Minority Over-sampling Technique)

**Implementation:**
```python
from imblearn.over_sampling import SMOTE

smote = SMOTE(sampling_strategy='auto', random_state=42)
X_train_balanced, y_train_balanced = smote.fit_resample(X_train_tfidf, y_train)
```

**Results:**
- Before SMOTE: Food 28%, Income 3%
- After SMOTE: All classes 14.29% (perfectly balanced)
- Synthetic samples created: ~40K additional records

### 1.6 Overfitting Detection System

**Implemented Checks:**

1. **Train-Test Gap Analysis**
   - Train accuracy vs Test accuracy
   - Gap > 5% indicates overfitting
   - Gap < -2% indicates underfitting

2. **5-Fold Cross-Validation**
   - Stability check across different data splits
   - Consistency between CV and test scores

3. **Learning Curves**
   - Visualize training progression
   - Identify convergence patterns
   - Detect overfitting early

4. **Confusion Matrices**
   - Error pattern analysis
   - Identify confused categories
   - Detect data leakage

**Findings:**
- Initial 50K balanced dataset: 100% accuracy (too easy)
- Recommended: Use 100K complex dataset with noise

### 1.7 Code Organization & Cleanup

**App Folder:**
- Deleted 4 backup files:
  - fintech_app_old_backup.py
  - fintech_app_safe_backup.py
  - fintech_app_v2_backup.py
  - fintech_app_v2_clean.py
- Kept only: v1 (fintech_app.py) and v2 (fintech_app_v2.py)

**Documentation Created:**
- APP_VERSIONS.md - Version comparison
- MIXED_DATASET_NOTEBOOK_GUIDE.md - Training guide
- TRAINING_INSTRUCTIONS.md - Jupyter setup
- DATA_GENERATION_SUMMARY.md - Dataset overview
- MIXED_DATASET_README.md - Data specifications
- DATASET_COMPARISON.md - Dataset comparison

### 1.8 New Pipeline Development

**Notebook:** `07_Complex_Balanced_ML_Pipeline.ipynb`

**Features:**
- Load 100K complex dataset
- TF-IDF vectorization (5000 features)
- SMOTE balancing in code
- Train 12 ML models
- Overfitting detection
- Save models with accuracy ≥ 90%

**Pipeline Steps:**
1. Load imbalanced data
2. Split train/test (80/20)
3. TF-IDF transformation
4. Apply SMOTE balancing
5. Train models on balanced data
6. Evaluate on original test set
7. Cross-validation & learning curves
8. Confusion matrix analysis

---

## 2. Technical Challenges & Solutions

### Challenge 1: 100% Accuracy on Balanced Dataset
**Problem:** All models achieved perfect accuracy, indicating dataset was too easy

**Root Cause:**
- Perfectly balanced classes (14.3% each)
- Simple, distinct patterns per category
- No noise or ambiguity

**Solution:**
- Generated complex 100K dataset with:
  - Realistic imbalance (Food 28%, Income 3%)
  - 20% ambiguous templates
  - 15% noise/typos
  - Overlapping patterns
- Use SMOTE balancing in code instead of pre-balancing

### Challenge 2: Sparse Matrix Length Error
**Problem:** `TypeError: sparse array length is ambiguous`

**Root Cause:** TF-IDF returns sparse matrix, `len()` doesn't work

**Solution:**
```python
# Before (error)
response_time_ms = (predict_time / len(X_test)) * 1000

# After (fixed)
response_time_ms = (predict_time / X_test.shape[0]) * 1000
```

### Challenge 3: Train-Test Split Parameter Typo
**Problem:** `TypeError: got an unexpected keyword argument 'stratified'`

**Root Cause:** Typo in parameter name

**Solution:**
```python
# Before (wrong)
train_test_split(X, y, stratified=y)

# After (correct)
train_test_split(X, y, stratify=y)
```

### Challenge 4: Memory Efficient Data Generation
**Problem:** Generating 1M records consumed high memory

**Solution:**
- Used generators for large datasets
- Progress indicators every 50K records
- Shuffled data after generation
- Saved directly to CSV without intermediate storage

---

## 3. Key Metrics & Performance

### Model Performance (English Dataset)

| Metric | Logistic Regression | Naive Bayes | LightGBM |
|--------|-------------------|-------------|----------|
| Accuracy | 98.41% | 98.23% | 98.17% |
| Precision | 98.42% | 98.24% | 98.18% |
| Recall | 98.41% | 98.23% | 98.17% |
| F1-Score | 98.41% | 98.23% | 98.17% |
| Training Time | 2.3s | 0.8s | 4.1s |
| Response Time | 0.02ms | 0.01ms | 0.03ms |
| Model Size | 2.1MB | 0.5MB | 3.8MB |

### Dataset Statistics

| Dataset | Records | Size | Language Mix | Balance |
|---------|---------|------|--------------|---------|
| English Original | 380K | 45MB | 100% English | Imbalanced |
| Mixed 1M | 1,000,000 | 51.78MB | 40% EN, 25% AR, 35% Mixed | Imbalanced |
| Code-switched 50K | 50,000 | 5.32MB | 100% Mixed | Balanced |
| Complex 100K | 100,000 | 9.13MB | 100% Mixed | Imbalanced |

### Storage Optimization Results

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Total Models | 12 | 8 | -33% |
| Storage Used | 450MB | 67MB | -85% |
| Avg Model Size | 37.5MB | 8.4MB | -78% |
| Load Time | 3.2s | 0.6s | -81% |

---

## 4. Files & Deliverables Created

### Code Files
- `scripts/generate_mixed_dataset.py` - 1M mixed dataset generator
- `scripts/generate_codeswitched_50k.py` - 50K balanced generator
- `scripts/generate_complex_dataset.py` - 100K complex generator
- `scripts/balance_and_train.py` - SMOTE balancing script
- `src/auto_filter_top3.py` - Model filtering utility
- `app/fintech_app.py` - Dashboard v1
- `app/fintech_app_v2.py` - Dashboard v2 (comparison)

### Notebooks
- `05_Advanced_Full_Dataset_Pipeline.ipynb` - English dataset pipeline
- `06_Mixed_Arabic_English_ML_Pipeline.ipynb` - 1M mixed dataset
- `07_Complex_Balanced_ML_Pipeline.ipynb` - 100K + SMOTE

### Data Files
- `data/raw/mixed_arabic_english_1M.csv` - 1M records
- `data/raw/codeswitched_50k.csv` - 50K balanced
- `data/raw/complex_codeswitched_100k.csv` - 100K complex

### Documentation
- `APP_VERSIONS.md`
- `MIXED_DATASET_NOTEBOOK_GUIDE.md`
- `TRAINING_INSTRUCTIONS.md`
- `DATA_GENERATION_SUMMARY.md`
- `DATASET_COMPARISON.md`
- `overfitting_check_cell.txt`

### Steering Files (Kiro Configuration)
- `~/.kiro/steering/communication-style.md` - Professional writing rules

---

## 5. Skills & Technologies Applied

### Machine Learning
- Supervised classification (7 categories)
- TF-IDF feature extraction (n-grams 1-2)
- SMOTE class balancing
- Cross-validation (5-fold)
- Hyperparameter tuning
- Ensemble methods
- Learning curve analysis
- Overfitting detection

### Data Engineering
- Large-scale data generation (1M records)
- Synthetic data creation with realistic patterns
- Class imbalance handling
- Data preprocessing and cleaning
- Noise injection for robustness
- Memory-efficient processing

### Programming & Tools
- Python 3.14
- scikit-learn, imbalanced-learn
- XGBoost, LightGBM, CatBoost
- pandas, numpy
- matplotlib, seaborn
- Streamlit (dashboard)
- Jupyter Notebooks
- Git version control

### Natural Language Processing
- Multilingual text processing (Arabic-English)
- Code-switching analysis
- TF-IDF vectorization
- Text classification
- Pattern recognition

### Software Engineering
- Modular code design
- Documentation best practices
- Code organization and cleanup
- Version control (Git)
- Configuration management (Kiro steering)

---

## 6. Learning Outcomes

### Technical Learnings
1. **Class Imbalance**: Learned SMOTE technique and when to apply it
2. **Overfitting Detection**: Implemented multiple validation methods
3. **Dataset Complexity**: Understood importance of realistic noise and ambiguity
4. **Multilingual NLP**: Handled code-switched text effectively
5. **Model Selection**: Balanced accuracy, speed, and size tradeoffs

### Best Practices
1. Always validate on unseen data
2. Use cross-validation for stability checks
3. Create challenging datasets to test robustness
4. Document decisions and reasoning
5. Keep code organized and clean
6. Use professional tone (avoid AI-generated markers)

### Problem-Solving Skills
1. Diagnosed 100% accuracy as overfitting indicator
2. Increased dataset complexity systematically
3. Implemented multiple overfitting checks
4. Balanced model performance vs deployment constraints

---

## 7. Next Week's Plan (December 4-11, 2026)

### Priority 1: Train Models on Complex Dataset
**Task:** Execute `07_Complex_Balanced_ML_Pipeline.ipynb`
- Train 12 models on 100K complex dataset
- Expected time: 2-3 hours
- Expected accuracy: 85-95% (realistic performance)
- Deliverables:
  - Trained models in `models/complex_models/`
  - Performance comparison report
  - Learning curves and confusion matrices

### Priority 2: Multilingual Model Integration
**Task:** Update Streamlit dashboards with multilingual models
- Integrate trained models from complex dataset
- Add language detection (Arabic vs English vs Mixed)
- Route transactions to appropriate model
- Display confidence scores by language
- Deliverables:
  - `fintech_app_v3.py` - Multilingual dashboard
  - Language detection module
  - Updated documentation

### Priority 3: Real-World Testing
**Task:** Test models on real user transactions
- Collect 100 real transaction samples
- Manual labeling by category
- Test all 3 top models
- Compare performance on real vs synthetic data
- Deliverables:
  - Real transaction dataset
  - Performance comparison report
  - Error analysis

### Priority 4: Model Deployment Preparation
**Task:** Prepare models for production deployment
- Optimize model size for deployment
- Create API endpoints (Flask/FastAPI)
- Implement batch prediction
- Add error handling and logging
- Deliverables:
  - API service (`api/predict.py`)
  - Docker container configuration
  - API documentation

### Priority 5: Presentation Preparation
**Task:** Prepare final presentation materials
- Create PowerPoint slides
- Prepare live demo script
- Record demo video (5-10 minutes)
- Prepare Q&A responses
- Deliverables:
  - Presentation slides
  - Demo video
  - Project summary report

---

## 8. Challenges & Risks for Next Week

### Technical Risks
1. **Model Performance**: Complex dataset may yield lower accuracy (85-90%)
   - Mitigation: Document as realistic performance, not failure
   - Acceptable threshold: 85% minimum

2. **Training Time**: 100K records may take 2-3 hours
   - Mitigation: Run overnight or use cloud GPU
   - Alternative: Train on subset first (50K)

3. **Real Data Availability**: May not have access to real transactions
   - Mitigation: Use publicly available transaction datasets
   - Alternative: Generate more realistic synthetic data

### Resource Risks
1. **Time Constraint**: Presentation in 1 week
   - Mitigation: Prioritize tasks, focus on key deliverables
   - Backup: Use current results if training incomplete

2. **Computational Resources**: Limited local GPU
   - Mitigation: Use Google Colab or cloud resources
   - Alternative: Train lightweight models only

---

## 9. Presentation Readiness

### Current Status: 80% Complete

**Ready for Presentation:**
- 12 ML models trained on English dataset
- Interactive Streamlit dashboards (v1 and v2)
- 3 datasets generated (1M, 50K, 100K)
- Performance metrics and comparisons
- Comprehensive documentation

**Needs Completion:**
- Train models on complex multilingual dataset
- Real-world testing results
- Deployment-ready API
- Final presentation slides

**Backup Plan:**
- Present English dataset results (98% accuracy)
- Demonstrate code-switched dataset generation
- Show dashboard functionality
- Explain multilingual approach (even if not fully trained)

---

## 10. Key Achievements Summary

1. **12 ML Models** trained and evaluated
2. **3 Datasets** generated (total 1.15M records)
3. **2 Interactive Dashboards** built with Streamlit
4. **383MB Storage** saved through optimization
5. **SMOTE Balancing** implemented and tested
6. **Overfitting Detection** system created
7. **Professional Codebase** organized and documented

---

## 11. Lessons Learned

### What Went Well
- Systematic approach to model selection
- Effective use of visualization for comparisons
- Good documentation practices
- Modular code design

### What Could Be Improved
- Earlier identification of overfitting issue
- More realistic dataset from the start
- Better time estimation for training
- Earlier focus on deployment aspects

### Key Takeaways
- Dataset quality matters more than quantity
- Overfitting detection is crucial
- Professional presentation requires clean code
- Documentation saves time in long run

---

## 12. Acknowledgments

**Tools & Libraries:**
- scikit-learn for ML algorithms
- imbalanced-learn for SMOTE
- Streamlit for dashboards
- Kiro IDE for development

**Resources:**
- VioletPro internship program
- Online ML communities
- Research papers on code-switching

---

## Appendix A: Command Reference

### Run Streamlit Dashboards
```bash
# Version 1 (single model)
python -m streamlit run app/fintech_app.py --server.port 8501

# Version 2 (top 3 comparison)
python -m streamlit run app/fintech_app_v2.py --server.port 8503
```

### Generate Datasets
```bash
# 1M mixed dataset
python scripts/generate_mixed_dataset.py

# 50K balanced code-switched
python scripts/generate_codeswitched_50k.py

# 100K complex challenging
python scripts/generate_complex_dataset.py
```

### Train Models
```bash
# Launch Jupyter
jupyter notebook notebooks/07_Complex_Balanced_ML_Pipeline.ipynb

# Or use JupyterLab
jupyter lab
```

---

## Appendix B: File Locations

### Models
- `models/filtered/` - Top English models
- `models/mixed_models/filtered/` - Multilingual models (pending)
- `models/complex_models/` - Complex dataset models (pending)

### Data
- `data/raw/mixed_arabic_english_1M.csv`
- `data/raw/codeswitched_50k.csv`
- `data/raw/complex_codeswitched_100k.csv`

### Reports
- `reports/mixed_dataset/` - Mixed dataset results
- `reports/complex_dataset/` - Complex dataset results
- `reports/Weekly_Reports/` - Weekly reports

---

**Report Prepared By:** Reem Osama  
**Date:** November 27, 2026  
**Next Review:** December 4, 2026

---
