# Real-World Conversational Query Test — Analysis

**Date:** 2026-12-13  
**Model:** LightGBM trained on v3 dataset  
**Test Set:** 85 hand-crafted conversational queries

---

## Results Summary

| Metric | Value |
|---|---|
| **Overall Accuracy** | **54.12%** (46/85 correct) |
| Arabic queries | 54.29% (19/35) |
| English queries | 42.86% (15/35) |
| Mixed queries | 80.00% (12/15) |
| Short queries (3-5 words) | 48.00% |
| Medium queries (6-12 words) | 57.14% |
| Long queries (13+ words) | 56.00% |
| Avg response time | 67.7 ms |

---

## Key Finding: Domain Mismatch

The model achieves **99.88% accuracy** on the test set but only **54% on conversational queries**.

### Training Data Style
```
Starbucks Coffee #4521 - Dubai Mall UAE (Mastercard)
IKEA Furniture Store - Invoice 7829 - VAT 15%
Uber Trip ID XT7291 - 15.3 km - Card ending 4521
```

### Real-World Query Style
```
grabbed coffee this morning
bought groceries today
took uber to airport early morning
```

The model is **optimized for structured transaction descriptions** (merchant names, payment methods, IDs) but **fails on natural conversational language**.

---

## Error Patterns

### 1. Generic verbs confuse the model
- "bought groceries today" → predicted as Financial Services (should be Food & Dining)
- "filled up gas" → predicted as Financial Services (should be Transportation)
- "transferred some cash" → predicted as Shopping & Retail (should be Financial Services)

### 2. Missing merchant names
Training data has explicit merchant names (Starbucks, IKEA), but conversational queries use generic descriptions ("grabbed coffee", "went shopping").

### 3. Contextual clues ignored
"mosque donation box" predicted as Entertainment & Recreation instead of Charity & Donations — the model doesn't understand the semantic context of "mosque" + "donation".

---

## What Works Well

**Mixed-language queries (80% accuracy)** — these still contain brand names:
- "اكلت في KFC اليوم" ✓
- "شريت من Amazon" ✓
- "رحت Starbucks مع صاحبي" ✓

Brand names act as strong signals even in conversational text.

---

## Recommendations

### Option 1: Retrain on conversational data
Generate synthetic conversational queries from the existing categories:
- "went to [merchant]" → category from merchant
- "paid [bill_type]" → Utilities & Services
- Use GPT/Gemini to rephrase transaction descriptions conversationally

### Option 2: Hybrid pipeline
1. Extract keywords (merchant names, verbs, objects)
2. If merchant found → use merchant-category mapping (high confidence)
3. If no merchant → use ML model on cleaned keywords

### Option 3: Fine-tune with conversational augmentation
- Keep existing training data (for transaction imports)
- Add 20k conversational queries per category
- Retrain with class weights to balance both styles

---

## Conclusion

The current model is **production-ready for transaction import/classification** (CSV uploads from banks) but **not ready for chatbot/voice assistant use cases** where users type free-form text.

For the demo/presentation, stick to transaction-style inputs or add a disclaimer: "Best results with merchant names or transaction descriptions."
