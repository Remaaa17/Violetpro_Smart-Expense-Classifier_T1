# Dataset Comparison

## 📊 Available Datasets

### 1. Original English Dataset
- **File:** `huggingface_full_dataset.csv`
- **Size:** ~10 MB
- **Records:** ~200,000
- **Language:** English only
- **Source:** Hugging Face
- **Use Case:** English-only model training

### 2. Arabic Only Dataset
- **File:** `arabic_only_transactions.csv`
- **Size:** ~1 MB
- **Records:** ~20,000
- **Language:** Arabic only
- **Region:** Egypt-focused
- **Use Case:** Arabic-specific model training

### 3. Mixed Dataset (Small) ⭐
- **File:** `mixed_arabic_english_50k.csv`
- **Size:** 2.5 MB
- **Records:** 50,000
- **Languages:** English (55%) + Arabic (45%)
- **Use Case:** Quick prototyping, small model testing

### 4. Mixed Dataset (Large) ⭐⭐⭐
- **File:** `mixed_arabic_english_1M.csv`
- **Size:** 50.16 MB
- **Records:** 1,000,000
- **Languages:** English (54.92%) + Arabic (45.08%)
- **Use Case:** Production-ready multilingual model training

---

## 🎯 Recommended Usage

| Project Goal | Recommended Dataset | Reason |
|-------------|---------------------|---------|
| English-only classification | `huggingface_full_dataset.csv` | Native English, clean data |
| Arabic-only classification | `arabic_only_transactions.csv` | Egyptian Arabic dialects |
| Multilingual prototype | `mixed_arabic_english_50k.csv` | Fast training, good for testing |
| **Production multilingual** | `mixed_arabic_english_1M.csv` | Large-scale, realistic distribution |
| Transfer learning baseline | `huggingface_full_dataset.csv` → Fine-tune on Arabic | Leverage English pre-training |
| Cross-lingual evaluation | All datasets | Test model generalization |

---

## 📈 Size Comparison

```
huggingface_full_dataset.csv:  ████████████████████ 10 MB (200K records)
arabic_only_transactions.csv:  ██ 1 MB (20K records)
mixed_arabic_english_50k.csv:  ████ 2.5 MB (50K records)
mixed_arabic_english_1M.csv:   ████████████████████████████████████████████████ 50 MB (1M records) ⭐
```

---

## 🌍 Language Distribution

### English Only Dataset
```
English: 100% ███████████████████████████████████████████████████
Arabic:    0%
```

### Arabic Only Dataset
```
English:   0%
Arabic:  100% ███████████████████████████████████████████████████
```

### Mixed Dataset (1M)
```
English: 54.92% ████████████████████████████
Arabic:  45.08% ███████████████████████
```

---

## 🎲 Category Distribution (1M Dataset)

```
Food & Dining:         300,134 ███████████████████████████████████
Shopping & Retail:     250,324 ██████████████████████████████
Transportation:        149,847 ██████████████████
Utilities & Services:  119,659 ██████████████
Entertainment:          99,996 ████████████
Healthcare:             49,915 ██████
Income:                 30,125 ████
```

---

## 💾 Storage Requirements

| Dataset | Disk Space | RAM (Loading) | GPU VRAM (Training) |
|---------|-----------|---------------|---------------------|
| 50K Mixed | 2.5 MB | ~50 MB | ~500 MB |
| **1M Mixed** | **50 MB** | **~1 GB** | **~2-4 GB** |
| Hugging Face | 10 MB | ~200 MB | ~1 GB |
| Arabic Only | 1 MB | ~20 MB | ~200 MB |

---

## ⚡ Training Time Estimates

**Hardware:** Standard GPU (e.g., T4, RTX 3060)

| Dataset | TF-IDF + Logistic | BERT Fine-tuning | XLM-RoBERTa |
|---------|-------------------|------------------|-------------|
| 50K Mixed | ~2 minutes | ~15 minutes | ~30 minutes |
| **1M Mixed** | **~30 minutes** | **~4 hours** | **~8 hours** |
| Hugging Face | ~8 minutes | ~1 hour | ~2 hours |

---

## 🎯 Training Recommendations

### For 1M Dataset:
1. **Start Small:** Train on 50K first to validate pipeline
2. **Use Sampling:** Train on stratified 100K-500K samples for faster iterations
3. **Batch Processing:** Use batch_size=32-64 for BERT models
4. **Early Stopping:** Monitor validation loss to avoid overfitting
5. **Distributed Training:** Use multiple GPUs if available

### Stratified Sampling Example:
```python
from sklearn.model_selection import train_test_split

# Use 20% of 1M data (200K records) for faster training
df_sample = df.groupby('category', group_keys=False).apply(
    lambda x: x.sample(frac=0.2, random_state=42)
)
print(f"Sample size: {len(df_sample):,}")
```

---

## 📊 Expected Model Performance

### On 1M Mixed Dataset:

| Model | Accuracy | Training Time | Model Size | Notes |
|-------|----------|---------------|------------|-------|
| **TF-IDF + Logistic** | 92-95% | 30 min | 10 MB | Fast, production-ready |
| **Multilingual BERT** | 95-97% | 4 hours | 500 MB | Best accuracy |
| **AraBERT + mBERT ensemble** | 96-98% | 8 hours | 1 GB | Highest quality |
| **XLM-RoBERTa Large** | 97-99% | 12 hours | 2 GB | SOTA, slow |

---

## 🚀 Quick Start

### Load 1M Dataset (Efficient)
```python
import pandas as pd

# Load in chunks for memory efficiency
chunk_size = 100000
chunks = []

for chunk in pd.read_csv('data/raw/mixed_arabic_english_1M.csv', chunksize=chunk_size):
    chunks.append(chunk)
    
df = pd.concat(chunks, ignore_index=True)
print(f"Loaded {len(df):,} records")
```

### Or use sampling:
```python
# Load 10% random sample (100K records)
df = pd.read_csv('data/raw/mixed_arabic_english_1M.csv', 
                 skiprows=lambda i: i>0 and random.random() > 0.1)
```

---

## ✅ Best Practices

1. **Always validate on holdout set** (not part of 1M data)
2. **Monitor for class imbalance** (Income category is only 3%)
3. **Handle mixed languages** properly in tokenization
4. **Consider currency/country as features** for better accuracy
5. **Use stratified splits** to maintain category distribution

---

**Generated:** January 2025  
**Author:** Reem Osama  
**Project:** Smart Expense Classifier
