# Dashboard v3 - User Guide

**Smart Expense Classifier - Multilingual Dashboard**  
**Version:** 3.0  
**Date:** November 28, 2024

---

## Overview

Dashboard v3 is the most advanced version with:
- ✅ Multilingual support (English, Arabic, Mixed)
- ✅ Automatic spelling correction
- ✅ Language detection with confidence scores
- ✅ All 5 models available
- ✅ Single model or compare all modes
- ✅ Real-time predictions

---

## Features

### 1. 🌍 Language Detection

**Automatic detection of:**
- **English:** >80% English characters
- **Arabic:** >80% Arabic characters  
- **Mixed/Code-switched:** 20-80% mix

**Confidence scores:**
- Shows percentage of English content
- Shows percentage of Arabic content
- Shows code-switching score

**Example:**
```
Input: "دفعت في Starbucks"
Detection: Mixed (60% Arabic, 40% English)
Code-switching: 80%
```

---

### 2. ✏️ Spelling Correction

**Automatically corrects:**

**English mistakes:**
- phne → phone
- fod → food
- coffe → coffee
- electrcity → electricity
- bil → bill
- parkng → parking
- tickt → ticket

**Arabic mistakes:**
- دفعتت → دفعت
- اشتريتت → اشتريت
- ملأتت → ملأت
- ووو → و

**Brand names:**
- Samung → Samsung
- Galxy → Galaxy
- Amazn → Amazon
- Netflx → Netflix
- Spotfy → Spotify

**Example:**
```
Input: "دفعتت في Starbucks coffe و croisant"
Corrected: "دفعت في Starbucks coffee و croissant"
Changes: دفعتت → دفعت, coffe → coffee, croisant → croissant
```

---

### 3. 🎯 Prediction Modes

#### Mode 1: Single Model
- Select one model from dropdown
- Fast prediction
- Detailed probability distribution
- Shows confidence score
- Bar chart visualization

#### Mode 2: Compare All Models
- Runs all 5 models simultaneously
- Shows consensus or disagreement
- Comparison table
- Most common prediction
- Detailed results for each model

---

### 4. 📊 Available Models

| Model | Accuracy | Speed | Best For |
|-------|----------|-------|----------|
| **Logistic Regression** | 98.41% | Fast | General use |
| **Naive Bayes** | 98.23% | Fastest | Real-time |
| **LightGBM** | 98.17% | Fast | Complex patterns |
| **XGBoost** | 97.95% | Medium | Ensemble |
| **Linear SVM** | 97.88% | Fast | Linear patterns |

---

## How to Use

### Installation

**Requirements:**
```bash
pip install streamlit joblib pandas numpy
```

**Run the app:**
```bash
streamlit run app/fintech_app_v3.py --server.port 8504
```

**Access:**
```
http://localhost:8504
```

---

### Step-by-Step Guide

#### Step 1: Select Mode
1. Open sidebar (click arrow on top-left)
2. Choose prediction mode:
   - **Single Model:** Select specific model
   - **Compare All Models:** Test all models

#### Step 2: Enable Features
- ✅ **Auto-correct spelling:** ON (recommended)
- ✅ **Show language detection:** ON (recommended)

#### Step 3: Enter Transaction
**Type or select example:**
- English: "Paid 50 EGP at Starbucks"
- Arabic: "دفعت فاتورة الكهرباء"
- Mixed: "دفعت في McDonald's على برجر"
- With errors: "دفعتت في Starbucks coffe"

#### Step 4: Click Classify
- Wait for analysis (1-2 seconds)
- View results:
  - Language detection
  - Spelling corrections (if any)
  - Category prediction
  - Confidence score
  - Probability distribution

#### Step 5: Review Results

**Single Model Mode:**
```
Category: Food & Dining
Confidence: 98.5%
Model Accuracy: 98.41%
[Bar chart of all category probabilities]
```

**Compare All Models:**
```
✅ Consensus: All models agree on "Food & Dining"
OR
⚠️ Disagreement: 3 different predictions
📊 Most Common: Food & Dining (3/5 models)

[Comparison table with all models]
```

---

## Example Test Cases

### Test Case 1: Pure English
```
Input: "Paid 50 EGP at Starbucks"
Expected:
  Language: English (100%)
  Category: Food & Dining
  Confidence: >95%
  Corrections: None
```

### Test Case 2: Pure Arabic
```
Input: "دفعت فاتورة الكهرباء"
Expected:
  Language: Arabic (100%)
  Category: Utilities & Services
  Confidence: >95%
  Corrections: None
```

### Test Case 3: Code-Switched
```
Input: "دفعت في Starbucks على قهوة"
Expected:
  Language: Mixed (60% Arabic, 40% English)
  Category: Food & Dining
  Confidence: >90%
  Corrections: None
```

### Test Case 4: With Spelling Errors
```
Input: "دفعتت في Starbucks coffe و croisant"
Expected:
  Language: Mixed
  Corrections: 
    - دفعتت → دفعت
    - coffe → coffee
    - croisant → croissant
  Category: Food & Dining
  Confidence: >90%
```

### Test Case 5: Ambiguous
```
Input: "اشتريت laptop bag من Amazon"
Expected:
  Language: Mixed
  Category: Shopping & Retail (or Electronics)
  Confidence: 70-85%
  Note: May have model disagreement
```

### Test Case 6: Multiple Corrections
```
Input: "Paid for electrcity bil and internet"
Expected:
  Language: English
  Corrections:
    - electrcity → electricity
    - bil → bill
  Category: Utilities & Services
  Confidence: >95%
```

### Test Case 7: Complex Mixed
```
Input: "رحت H&M store واشتريت summer collection"
Expected:
  Language: Mixed (70% Arabic, 30% English)
  Code-switching: 85%
  Category: Shopping & Retail
  Confidence: >90%
```

### Test Case 8: Brand Name Errors
```
Input: "اشتريت Samung Galxy من shop"
Expected:
  Language: Mixed
  Corrections:
    - Samung → Samsung
    - Galxy → Galaxy
  Category: Shopping & Retail
  Confidence: >85%
```

---

## UI Components

### Header Section
```
💰 Smart Expense Classifier v3
Multilingual Transaction Classification with Spelling Correction
```

### Sidebar Settings
```
⚙️ Settings
- Prediction Mode: [Single Model | Compare All Models]
- Select Model: [Dropdown]
- ✓ Auto-correct spelling
- ✓ Show language detection
```

### Input Section
```
📝 Enter Transaction
[Text input box]
🔍 Classify [Button]

📌 Try Example Transactions
  [English examples]
  [Arabic examples]
  [Mixed examples]
  [With spelling errors]
```

### Results Section

**Language Detection:**
```
🌍 Language Detection
[English Badge] [Arabic Badge] [Mixed Badge]
English: 60%
Arabic: 40%
Code-Switching: 80%
```

**Spelling Corrections:**
```
✏️ Spelling Corrections Applied
Original: دفعتت في Starbucks coffe
Corrected: دفعت في Starbucks coffee
Changes: دفعتت → دفعت, coffe → coffee
```

**Prediction (Single Model):**
```
[Blue box with gradient]
Logistic Regression
📁 Food & Dining
Confidence: 98.5%
Model Accuracy: 98.41%

[Bar chart of probabilities]
```

**Prediction (All Models):**
```
🎯 All Model Predictions
[Comparison table]

✅ Consensus: All models agree on Food & Dining
OR
⚠️ Disagreement: 3 different predictions
📊 Most Common: Food & Dining (3/5 models)

📊 Detailed Results [Expandable]
```

### Footer Section
```
📊 Model Performance
[Table of all models with accuracies]

📈 Project Statistics
Models Loaded: 5
Languages Supported: 3
Categories: 7
Avg Accuracy: 98.11%
```

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Enter` | Submit after typing in text box |
| `Ctrl + Enter` | Alternative submit |
| `Esc` | Close sidebar |

---

## Troubleshooting

### Issue 1: Models not loading
**Error:** "No models found!"

**Solution:**
```bash
# Check models directory
ls models/production/

# Should contain:
# - logistic_regression.joblib
# - logistic_regression_tfidf.joblib
# - naive_bayes.joblib
# - naive_bayes_tfidf.joblib
# - lightgbm.joblib
# - lightgbm_tfidf.joblib
# ... etc
```

### Issue 2: Slow predictions
**Problem:** Takes >5 seconds to predict

**Solution:**
- Use "Single Model" mode
- Select Naive Bayes (fastest model)
- Close other applications

### Issue 3: Spelling correction not working
**Problem:** Errors not being corrected

**Solution:**
- Ensure "Auto-correct spelling" is checked
- Check if error is in correction dictionary
- Some errors may not be recognized

### Issue 4: Language detection wrong
**Problem:** Mixed text detected as pure language

**Solution:**
- This is expected for very short texts
- Language detection works best with 20+ characters
- Brand names may affect detection

---

## Performance Benchmarks

### Prediction Speed
- Single model: 0.1-0.2 seconds
- All models: 0.5-1.0 seconds
- Loading time: 2-3 seconds (first time only)

### Accuracy by Language

| Language | Expected Accuracy |
|----------|-------------------|
| English | 98%+ |
| Arabic | 95%+ |
| Mixed | 90-95% |
| With errors (corrected) | 92-97% |

### Spelling Correction Coverage

| Type | Coverage |
|------|----------|
| Common English errors | ~30 patterns |
| Common Arabic errors | ~10 patterns |
| Brand name errors | ~15 patterns |
| Total corrections | ~55 patterns |

---

## Comparison with Previous Versions

| Feature | v1 | v2 | v3 |
|---------|----|----|-----|
| **Models** | 1 | 3 | 5 ✅ |
| **Languages** | English only | English only | 3 languages ✅ |
| **Spelling correction** | ❌ | ❌ | ✅ |
| **Language detection** | ❌ | ❌ | ✅ |
| **Mode selection** | Fixed | Fixed | Flexible ✅ |
| **Examples** | Basic | Basic | Comprehensive ✅ |
| **UI** | Simple | Comparison | Advanced ✅ |
| **Confidence scores** | Yes | Yes | Yes + by language ✅ |

---

## Advanced Features

### 1. Batch Processing (Future)
Upload CSV file with multiple transactions:
```csv
transaction_description
"Paid at Starbucks"
"دفعت فاتورة الكهرباء"
"اشتريت من Amazon"
```

Download results with predictions.

### 2. Export Results (Future)
Export predictions to:
- CSV file
- JSON file
- PDF report

### 3. Custom Corrections (Future)
Add your own spelling corrections:
```python
custom_corrections = {
    'my_typo': 'correct_spelling'
}
```

---

## Code Structure

```python
# Main components
main()                              # Entry point
├── load_models()                   # Load all models
├── detect_language()               # Detect language
├── get_language_confidence()       # Language scores
├── correct_common_mistakes()       # Spelling correction
├── clean_text()                    # Text normalization
├── predict_with_model()           # Single prediction
├── predict_with_all_models()      # All predictions
└── display_* functions            # UI components
```

---

## API Reference

### Language Detection

```python
detect_language(text: str) -> str
# Returns: "English", "Arabic", "Mixed", or "Unknown"

get_language_confidence(text: str) -> dict
# Returns: {"English": 60.0, "Arabic": 40.0, "Mixed": 80.0}
```

### Spelling Correction

```python
correct_common_mistakes(text: str) -> tuple
# Returns: (corrected_text, list_of_corrections)

clean_text(text: str) -> str
# Returns: cleaned and normalized text
```

### Prediction

```python
predict_with_model(text: str, model_data: dict) -> dict
# Returns: {
#   'category': str,
#   'confidence': float,
#   'probabilities': dict
# }

predict_with_all_models(text: str, models: dict) -> dict
# Returns: {model_name: prediction_result, ...}
```

---

## Tips for Best Results

1. **Be descriptive:** "Paid 50 EGP at Starbucks" is better than "coffee"
2. **Mix languages naturally:** Use brand names as they appear
3. **Don't worry about typos:** Auto-correction will fix common mistakes
4. **Use compare mode:** When uncertain, see all model predictions
5. **Check language detection:** Verify it matches your input
6. **Review corrections:** Make sure auto-corrections are correct

---

## Known Limitations

1. **Short texts:** <10 characters may have low confidence
2. **Unknown brands:** New/unknown brands may not be corrected
3. **Context-dependent:** "gym membership" could be Healthcare or Entertainment
4. **Rare languages:** Only supports English and Arabic
5. **Complex errors:** Very unusual misspellings may not be caught

---

## Future Improvements

- [ ] Add more languages (French, Spanish)
- [ ] Improve spelling correction with ML
- [ ] Add confidence threshold settings
- [ ] Batch processing support
- [ ] Export results feature
- [ ] Custom correction dictionary
- [ ] Voice input support
- [ ] Mobile-responsive UI
- [ ] Dark mode theme
- [ ] History of predictions

---

## Changelog

### Version 3.0 (November 28, 2024)
- ✅ Added multilingual support (English, Arabic, Mixed)
- ✅ Added automatic spelling correction
- ✅ Added language detection with confidence scores
- ✅ Added all 5 models support
- ✅ Added single vs compare all modes
- ✅ Improved UI with better styling
- ✅ Added comprehensive examples
- ✅ Added detailed results view

### Version 2.0
- Added top 3 models comparison
- Added performance charts
- Added color-coded accuracy badges

### Version 1.0
- Basic single model prediction
- Simple UI

---

## Support

**Issues?** Check:
1. Models are in correct directory
2. All dependencies installed
3. Text encoding is UTF-8
4. Port 8504 is available

**Documentation:** See main project README

---

**Developed by:** Reem Osama  
**Organization:** VioletPro Internship  
**Project:** Smart Expense Classifier  
**Version:** 3.0  
**Date:** November 28, 2024
