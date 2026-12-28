# Mixed Arabic-English Transaction Dataset

## 📊 Dataset Overview

**File:** `mixed_arabic_english_1M.csv`  
**Records:** 1,000,000 transactions  
**Size:** 50.16 MB  
**Languages:** Arabic, English, Mixed  
**Generated:** January 2025

## 🎯 Purpose

This large-scale dataset simulates realistic multilingual transaction data for training robust NLP models that can handle:
- Pure English transactions (international markets)
- Pure Arabic transactions (MENA region)
- Mixed Arabic-English transactions (common in Arab countries with global brands)

## 📈 Distribution Statistics

### Category Distribution (Realistic Imbalance)

| Category | Count | Percentage | Notes |
|----------|-------|------------|-------|
| **Food & Dining** | 300,134 | 30.01% | Most frequent (daily purchases) |
| **Shopping & Retail** | 250,324 | 25.03% | Second most common |
| **Transportation** | 149,847 | 14.98% | Regular commutes |
| **Utilities & Services** | 119,659 | 11.97% | Monthly bills |
| **Entertainment & Recreation** | 99,996 | 10.00% | Leisure activities |
| **Healthcare & Medical** | 49,915 | 4.99% | Occasional medical expenses |
| **Income** | 30,125 | 3.01% | Least frequent (monthly salaries) |

### Language Distribution

| Language Type | Count | Percentage |
|---------------|-------|------------|
| **English Only** | 549,225 | 54.92% |
| **Contains Arabic** | 450,775 | 45.08% |
| - Pure Arabic | ~300,000 | ~30% |
| - Mixed Arabic-English | ~150,000 | ~15% |

### Geographic Distribution

| Country | Count | Percentage | Region |
|---------|-------|------------|--------|
| India | ~110,000 | ~11% | Asia |
| Canada | ~110,000 | ~11% | North America |
| UK | ~109,000 | ~11% | Europe |
| Australia | ~109,000 | ~11% | Oceania |
| USA | ~108,000 | ~11% | North America |
| UAE | ~90,000 | ~9% | MENA |
| Jordan | ~90,000 | ~9% | MENA |
| Egypt | ~89,000 | ~9% | MENA |
| Saudi Arabia | ~89,000 | ~9% | MENA |
| Morocco | ~88,000 | ~9% | MENA |

## 🔤 Language Examples

### Pure English Transactions
```
Starbucks coffee purchase
Amazon electronics purchase
Netflix monthly subscription
Uber ride to airport
Doctor consultation fee
```

### Pure Arabic Transactions
```
شراء من مطعم ماكدونالدز (Purchase from McDonald's restaurant)
فاتورة الكهرباء (Electricity bill)
مرتب الشهر (Monthly salary)
تذكرة سينما (Cinema ticket)
صيدلية أدوية (Pharmacy medicines)
```

### Mixed Arabic-English Transactions
```
شراء من مطعم ماكدونالدز Amazon
توصيل طلبات Netflix
عصير طبيعي من المحل Nike
كارتينج سباق Samsung
شاي وقهوة Apple
```

## 💱 Currency Coverage

| Currency | Countries | Sample Transactions |
|----------|-----------|---------------------|
| **USD** | USA | ~108,000 |
| **GBP** | UK | ~109,000 |
| **CAD** | Canada | ~110,000 |
| **AUD** | Australia | ~109,000 |
| **INR** | India | ~110,000 |
| **EGP** | Egypt | ~89,000 |
| **SAR** | Saudi Arabia | ~89,000 |
| **AED** | UAE | ~90,000 |
| **JOD** | Jordan | ~90,000 |
| **MAD** | Morocco | ~88,000 |

## 🎲 Realistic Imbalance Design

This dataset intentionally mimics real-world transaction patterns:

### High Frequency Categories
- **Food & Dining (30%):** Daily/multiple times per day
  - Coffee shops, restaurants, grocery stores
  - Both quick meals and family dining

- **Shopping & Retail (25%):** Weekly purchases
  - Clothing, electronics, household items
  - Online and in-store shopping

### Medium Frequency Categories
- **Transportation (15%):** Daily commutes + occasional trips
  - Gas, public transport, ride-sharing
  - Parking, tolls, vehicle maintenance

- **Utilities & Services (12%):** Monthly bills
  - Electricity, water, internet, phone
  - Home maintenance, cleaning services

- **Entertainment (10%):** Weekly leisure
  - Streaming services, cinema, sports
  - Gym memberships, hobbies

### Low Frequency Categories
- **Healthcare (5%):** Occasional medical needs
  - Doctor visits, prescriptions, lab tests
  - Irregular and unpredictable

- **Income (3%):** Monthly/bi-weekly
  - Salaries, freelance payments, bonuses
  - Most infrequent but important category

## 🧪 Use Cases

### Model Training
- Train multilingual NLP models for transaction classification
- Test model robustness with mixed language inputs
- Evaluate performance across imbalanced categories

### Real-World Simulation
- Mimics actual banking transaction distribution
- Tests model handling of code-switching (Arabic + English brands)
- Validates cross-lingual transfer learning

### Benchmarking
- Compare Arabic-only vs English-only vs Mixed model performance
- Evaluate handling of brand names in Arabic context
- Test currency and country classification accuracy

## 📝 Column Schema

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `transaction_description` | string | Transaction text (Arabic/English/Mixed) | "شراء من مطعم ماكدونالدز Amazon" |
| `category` | string | Transaction category (7 classes) | "Food & Dining" |
| `country` | string | Transaction origin country | "Egypt" |
| `currency` | string | Transaction currency code | "EGP" |

## 🚀 Quick Start

### Load Dataset
```python
import pandas as pd

df = pd.read_csv('data/raw/mixed_arabic_english_1M.csv')
print(f"Total records: {len(df):,}")
print(df['category'].value_counts())
```

### Filter by Language
```python
# Arabic transactions
arabic_df = df[df['transaction_description'].str.contains('[\u0600-\u06FF]', regex=True)]

# English only
english_df = df[~df['transaction_description'].str.contains('[\u0600-\u06FF]', regex=True)]
```

### Split by Region
```python
# MENA region
mena_df = df[df['country'].isin(['Egypt', 'Saudi Arabia', 'UAE', 'Jordan', 'Morocco'])]

# Western countries
western_df = df[df['country'].isin(['USA', 'UK', 'Canada', 'Australia'])]
```

## 📚 Training Recommendations

### Preprocessing
- Use multilingual tokenizers (e.g., `bert-base-multilingual-cased`)
- Keep brand names intact (McDonald's, Amazon, Netflix)
- Handle diacritics in Arabic text carefully

### Model Selection
- **For Arabic:** AraBERT, CAMeLBERT, ArabicBERT
- **For Multilingual:** mBERT, XLM-RoBERTa
- **For English:** BERT, RoBERTa, DistilBERT

### Train-Test Split
```python
from sklearn.model_selection import train_test_split

# Stratified split to maintain category distribution
train_df, test_df = train_test_split(
    df, 
    test_size=0.2, 
    stratify=df['category'], 
    random_state=42
)
```

## 🎯 Expected Performance

Based on similar datasets:

| Model Type | Expected Accuracy | Notes |
|------------|-------------------|-------|
| Multilingual BERT | 92-95% | Best for mixed data |
| English-only BERT | 85-88% | Struggles with Arabic |
| Arabic-only Model | 80-85% | Poor on English brands |
| TF-IDF + Logistic | 88-92% | Surprisingly robust |

## ⚠️ Limitations

1. **Synthetic Data:** Generated, not real transactions
2. **Simplified Patterns:** Real data has more noise and variations
3. **Limited Categories:** Only 7 categories vs 100+ in real banking
4. **No Amounts:** Transaction values not included
5. **Perfect Labels:** No labeling errors (unrealistic)

## 🔄 Updates & Versions

- **v2.0 (January 2025):** 1 Million records dataset
- **v1.0 (January 2025):** Initial 50K dataset
- Future: Consider adding transaction amounts, timestamps, merchant IDs

## 📧 Contact

**Project:** Smart Expense Classifier  
**Developer:** Reem Osama  
**Organization:** VioletPro Internship  

---

Generated using `scripts/generate_mixed_dataset.py`
