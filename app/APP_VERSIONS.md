# Streamlit App Versions

## 📱 Available Versions

### Version 1: `fintech_app.py` (Original)
- **Size:** 31.69 KB
- **Last Updated:** November 24, 2026
- **Port:** 8501
- **Features:**
  - Single model (Logistic Regression)
  - 98.41% accuracy
  - Clean UI with no emojis (icons only)
  - Equal-sized buttons
  - Professional dark theme
  - Real-time transaction classification

**Run Command:**
```bash
python -m streamlit run app/fintech_app.py --server.port 8501
```

---

### Version 2: `fintech_app_v2.py` (Final Working - Top 3 Models)
- **Size:** 31.94 KB
- **Last Updated:** November 24, 2026
- **Port:** 8503
- **Features:**
  - **Top 3 Models:** Logistic Regression, Naive Bayes, LightGBM
  - Side-by-side model comparison
  - All 12 models performance page
  - Interactive charts and visualizations
  - Equal-sized buttons
  - Icon-based UI (no emojis)
  - CSV export functionality
  - Professional dark theme

**Run Command:**
```bash
python -m streamlit run app/fintech_app_v2.py --server.port 8503
```

---

## 🎯 Which Version to Use?

### Use Version 1 (`fintech_app.py`) when:
- ✅ Single best model is sufficient
- ✅ Faster loading time needed
- ✅ Simpler UI preferred
- ✅ Production deployment (single model)

### Use Version 2 (`fintech_app_v2.py`) when:
- ✅ Model comparison needed
- ✅ Demo/presentation purposes
- ✅ Showcasing multiple models
- ✅ Analyzing model performance differences

---

## 📊 Feature Comparison

| Feature | Version 1 | Version 2 |
|---------|-----------|-----------|
| **Models** | 1 (Logistic) | 3 (Logistic, Naive Bayes, LightGBM) |
| **Tabs** | Single view | 2 tabs (Comparison + All Models) |
| **Performance Page** | ❌ | ✅ (12 models with charts) |
| **Side-by-side Comparison** | ❌ | ✅ |
| **CSV Export** | ❌ | ✅ |
| **Loading Time** | Faster | Slightly slower (loads 3 models) |
| **Memory Usage** | ~100 MB | ~150 MB |
| **UI Style** | Clean, minimalist | Feature-rich |

---

## 🗂️ Supporting Files

### `style.py`
- Shared styling utilities
- CSS theme definitions
- Color schemes

### `README.md`
- General app documentation
- Setup instructions
- Usage guide

### `assets/`
- Logo and image files
- Static resources

### `__pycache__/`
- Python bytecode cache (auto-generated)

---

## 🚀 Quick Start

### Run Both Versions Simultaneously
```bash
# Terminal 1 - Version 1
python -m streamlit run app/fintech_app.py --server.port 8501

# Terminal 2 - Version 2
python -m streamlit run app/fintech_app_v2.py --server.port 8503
```

Access:
- Version 1: http://localhost:8501
- Version 2: http://localhost:8503

---

## 🧹 Cleanup History

**Deleted Files (November 24, 2026):**
- ❌ `fintech_app_old_backup.py` (36.25 KB) - Old backup
- ❌ `fintech_app_safe_backup.py` (21.26 KB) - Safety backup
- ❌ `fintech_app_v2_backup.py` (33.83 KB) - V2 backup
- ❌ `fintech_app_v2_clean.py` (21.26 KB) - Duplicate

**Reason:** Keeping only production-ready versions to maintain clean codebase.

---

## 📝 Development Notes

### Version History
1. **v1.0** - Initial single-model implementation
2. **v2.0** - Added top 3 models with comparison features
3. **Cleanup** - Removed all backup/duplicate files

### Key Improvements in V2
- Multi-model support (3 models simultaneously)
- Performance comparison visualization
- Enhanced CSV reporting
- All 12 models historical performance page
- Better user experience for model evaluation

---

## 🔄 Maintenance

### Keep These Files Updated
- ✅ `fintech_app.py` - Main production app
- ✅ `fintech_app_v2.py` - Demo/comparison app
- ✅ `README.md` - Documentation
- ✅ `style.py` - Shared styles

### Never Commit
- ❌ `__pycache__/` (add to .gitignore)
- ❌ Backup files (`*_backup.py`)
- ❌ Test files (`*_test.py`)

---

## 📧 Support

**Project:** Smart Expense Classifier  
**Developer:** Reem Osama  
**Organization:** VioletPro Internship  
**Last Updated:** January 2025
