# Gradio Demos Comparison

## Overview

Two interactive Gradio demos to test and compare trained ML models for expense classification.

## Demo 1: Complex Code-Switched Models

**File:** `demo_complex_codeswitched.py`  
**URL:** http://localhost:7860  
**Models Location:** `models/complex_codeswitched_models/`

### Dataset
- **Source:** complex_codeswitched_100k.csv
- **Size:** 100,000 transactions
- **Languages:** Heavy Arabic-English code-switching with spelling variations
- **Complexity:** High - Complex mixed patterns

### Models (5)
| Model | Test Accuracy | Training Time | File Size |
|-------|--------------|---------------|-----------|
| Naive Bayes | 83.21% | 0.12s | 100 KB |
| LightGBM | 82.61% | 36.26s | 2.5 MB |
| Random Forest | 82.52% | 31.60s | 6.7 MB |
| Linear SVM | 82.37% | 91.52s | 50 KB |
| Logistic Regression | 82.32% | 6.11s | 50 KB |

### Key Features
- Generate synthetic code-switched transactions
- Compare all 5 models simultaneously
- Response time measurement (ms)
- Batch testing (5-50 transactions)
- Category-specific generation

### Best Use Case
Testing complex multilingual transactions with heavy code-switching and spelling mistakes.

---

## Demo 2: Validation Models

**File:** `demo_validation_models.py`  
**URL:** http://localhost:7861  
**Models Location:** `models/validation_models/`

### Dataset
- **Source:** mixed_arabic_english_1M.csv
- **Size:** 1,000,000 transactions
- **Languages:** Mixed Arabic-English
- **Complexity:** Medium - Standard mixed patterns

### Models (4)
| Model | File Size | Notes |
|-------|-----------|-------|
| Naive Bayes | 211 KB | Full validation approach |
| LightGBM | 886 KB | Gradient boosting |
| Linear SVM | 106 KB | Support vector machine |
| Logistic Regression | 106 KB | Linear classifier |

**Note:** Random Forest not included (trained but file doesn't exist in directory)

### Key Features
- Train/Validation/Test split approach
- Proper overfitting detection
- Based on notebook 08 validation pipeline
- Generate test data
- Batch testing
- Response time comparison

### Best Use Case
Production-ready models with proper validation, trained on larger dataset (1M transactions).

---

## Side-by-Side Comparison

| Feature | Complex Code-Switched | Validation Models |
|---------|----------------------|-------------------|
| **Dataset Size** | 100K | 1M |
| **Models Count** | 5 | 4 |
| **Language Complexity** | High (heavy code-switching) | Medium (standard mixed) |
| **Training Approach** | Standard split | Validation-focused |
| **Port** | 7860 | 7861 |
| **Best Model** | Naive Bayes (83.21%) | TBD (validation metrics) |
| **Response Time** | ~1-10ms | ~1-10ms |
| **File Size Total** | ~9.5 MB | ~1.3 MB |

---

## Which Demo to Use?

### Use Complex Code-Switched Demo (7860) When:
- Testing heavily mixed Arabic-English text
- Need to handle spelling mistakes
- Want comprehensive model comparison (5 models)
- Testing synthetic data generation
- Need category-specific test cases

### Use Validation Models Demo (7861) When:
- Need production-ready models
- Want proper validation metrics
- Working with larger training dataset
- Need overfitting detection results
- Following best ML practices

---

## Running Both Demos

### Start Both:
```bash
# Terminal 1 - Complex Code-Switched
cd Smart-Expense-Classifier
python demo_complex_codeswitched.py
# Access at: http://localhost:7860

# Terminal 2 - Validation Models
cd Smart-Expense-Classifier
python demo_validation_models.py
# Access at: http://localhost:7861
```

### Currently Running:
- ✅ Complex Code-Switched Demo: http://localhost:7860
- ✅ Validation Models Demo: http://localhost:7861

---

## Test Examples for Both Demos

### Simple English
```
bought coffee from Starbucks
paid electricity bill
uber ride downtown
```

### Simple Arabic
```
اشتريت قهوة
دفعت الفاتورة
ركبت تاكسي
```

### Code-Switched (Works better on Complex demo)
```
اشتريت coffee من Starbucks
bought ملابس from mall
paid for electricity والانترنت
```

### With Mistakes (Complex demo handles better)
```
boughtt coffe from Starbux
payed electrcity bil
اشتريتت mobil phne
```

---

## Performance Expectations

### Response Time
Both demos should respond in **1-10 milliseconds** per prediction:
- Naive Bayes: ~1-2 ms (fastest)
- Logistic Regression: ~2-3 ms
- Linear SVM: ~2-3 ms
- LightGBM: ~5-10 ms
- Random Forest: ~5-10 ms

### Accuracy
- **Complex Code-Switched:** 82-83% (on complex mixed data)
- **Validation Models:** Expected similar or better (larger training set)

---

## Demo Features Comparison

### Both Demos Include:
✅ Single prediction tab  
✅ Generate & test tab  
✅ Batch testing tab  
✅ Model info tab  
✅ All models comparison  
✅ Response time measurement  
✅ Confidence scores  

### Unique to Complex Demo:
- 5 models instead of 4
- Category-specific generation buttons
- Spelling mistakes in generated data
- Trained on 100K complex dataset

### Unique to Validation Demo:
- Trained on 1M dataset
- Proper validation approach
- Based on notebook 08 pipeline
- Overfitting detection metrics

---

## Files Created

```
Smart-Expense-Classifier/
├── demo_complex_codeswitched.py          # Demo 1 (port 7860)
├── demo_validation_models.py             # Demo 2 (port 7861)
├── models/
│   ├── complex_codeswitched_models/      # 5 models for Demo 1
│   └── validation_models/                # 4 models for Demo 2
└── GRADIO_DEMOS_COMPARISON.md            # This file
```

---

## Next Steps

1. **Compare Performance:**
   - Run same transactions through both demos
   - Compare accuracy and response times
   - Document which works better for different use cases

2. **Integration:**
   - Add to Dashboard v3 as model options
   - Create unified interface

3. **Production:**
   - Choose best-performing models
   - Deploy to production environment

4. **Presentation:**
   - Use demos for internship presentation
   - Show real-time predictions
   - Demonstrate multilingual capabilities

---

**Created:** December 3, 2026  
**Status:** Both demos running and ready to test  
**Access:** 
- Complex: http://localhost:7860
- Validation: http://localhost:7861
