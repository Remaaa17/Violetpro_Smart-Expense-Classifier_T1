# 🎯 Smart Expense Classifier - Demo Application

This folder contains the main demo application for the Smart Expense Classifier.

---

## 📱 Main Application

### **fintech_app.py** - Professional FinTech Interface 🏆

**Purpose:** Production-ready Streamlit application with professional dark theme

**Features:**
- ✨ Modern FinTech dark theme design
- 📊 Interactive dashboard with analytics
- 🔍 Single and batch transaction testing
- 📈 Real-time category distribution charts
- 💳 Professional layout with sidebar navigation
- ⚡ Instant AI predictions
- 🎯 Confidence scores with visual indicators

**Usage:**
```bash
cd Smart-Expense-Classifier
streamlit run app/fintech_app.py
```

**Browser:** Automatically opens at `http://localhost:8501`

---

## 🎨 Styling Module

### **style.py** - Custom Styling Components

Contains reusable styling functions for Streamlit applications.

**Components:**
- Custom CSS themes
- Styled UI components
- Color schemes
- Layout helpers

**Usage:**
```python
from style import apply_theme, custom_component
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install streamlit joblib pandas numpy plotly scikit-learn
```

### 2. Run the Application
```bash
streamlit run app/fintech_app.py
```

### 3. Use the App
1. Enter transaction description in the input field
2. Click "Classify Transaction"
3. View predicted category and confidence score
4. Try batch testing with multiple transactions
5. Explore analytics and visualizations

---

## 🎯 For Presentation (October 27, 2026)

### Demo Script (5-10 minutes):

**Opening:**
"This is the Smart Expense Classifier - an AI system that automatically categorizes financial transactions with 98.41% accuracy."

**Live Demo - Sample Transactions:**
```
Amazon purchase electronics $299
Uber ride to downtown
Monthly rent payment
Doctor appointment checkup
Starbucks coffee morning
```

**Show:**
- Real-time predictions
- Confidence scores
- Category distribution charts
- Analytics dashboard

**Technical Highlights:**
- 98.41% accuracy (Logistic Regression)
- Trained on 100K+ transactions
- Sub-millisecond response time
- Production-ready architecture

---

## ⚙️ Model Configuration

**Current Models:**
- Located in: `../models/production/`
- Best model: `full_dataset_logistic_regression.joblib` (98.41%)
- Vectorizer: `full_dataset_tfidf_vectorizer.joblib`
- Encoder: `full_dataset_label_encoder.joblib`

**Legacy Model:**
- `final_expense_classifier.joblib` (if app uses this, copy from `legacy_models/`)

---

## 🔧 Troubleshooting

### Model Not Found Error:
```bash
# Copy legacy model to root models folder
copy ..\models\legacy_models\final_expense_classifier.joblib ..\models\
```

OR update app to use production model:
```python
model = joblib.load('../models/production/full_dataset_logistic_regression.joblib')
```

### Port Already in Use:
```bash
streamlit run app/fintech_app.py --server.port 8502
```

### Dependencies Missing:
```bash
pip install -r requirements.txt
```

---

## 📊 Supported Transaction Categories

- 💳 **Shopping & Retail** - Purchases, e-commerce
- 🚗 **Transportation** - Uber, Lyft, gas, parking
- 🏠 **Housing & Utilities** - Rent, electricity, water
- 🍔 **Food & Dining** - Restaurants, groceries
- 🏥 **Healthcare & Medical** - Doctors, pharmacy, insurance
- 🎓 **Education** - Tuition, books, courses
- 🎬 **Entertainment** - Movies, games, subscriptions
- ✈️ **Travel** - Flights, hotels, vacation
- 💰 **Financial Services** - Bank fees, transfers
- 📱 **Telecommunications** - Phone, internet bills

---

## 📂 Project Structure

```
app/
├── fintech_app.py          # Main demo application (USE THIS)
├── style.py                # Styling module
└── README.md               # This file

models/
├── production/             # Production-ready models (98%+ accuracy)
│   ├── full_dataset_logistic_regression.joblib
│   ├── full_dataset_naive_bayes.joblib
│   ├── full_dataset_lightgbm.joblib
│   ├── full_dataset_tfidf_vectorizer.joblib
│   └── full_dataset_label_encoder.joblib
│
└── legacy_models/          # Older models
    └── final_expense_classifier.joblib
```

---

## ✅ Pre-Demo Checklist

- [ ] Model files are accessible
- [ ] App runs without errors: `streamlit run app/fintech_app.py`
- [ ] Internet connection available
- [ ] Sample transactions prepared
- [ ] Tested on presentation laptop
- [ ] Screenshot backup (in case of technical issues)

---

## 📝 Notes

- Application uses Google Inter font for professional appearance
- Dark theme optimized for readability
- Responsive design works on different screen sizes
- All predictions are real-time (no pre-computed results)

---

## 🎯 Performance Metrics

| Metric | Value |
|--------|-------|
| **Accuracy** | 98.41% |
| **Prediction Speed** | 1.37M predictions/sec |
| **Response Time** | <1 millisecond |
| **Model Size** | 0.38 MB |
| **Training Time** | 84 seconds |

---

**Last Updated:** January 2025  
**Demo Date:** October 27, 2026 at 10:30 AM  
**Status:** ✅ Production Ready

**For questions or issues, check:** `../MODEL_OPTIMIZATION_REPORT.md` and `../DEMO_APPS_ANALYSIS.md`
