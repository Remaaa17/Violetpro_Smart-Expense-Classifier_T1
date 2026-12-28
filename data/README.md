# Data

| File in `raw/` | Records | Language | Made by |
|---|---|---|---|
| `huggingface_full_dataset.csv` | 4.5M | English | Public: [mitulshah/transaction-categorization](https://huggingface.co/datasets/mitulshah/transaction-categorization). Too large for Git, download it with `data/scripts/download_huggingface_data.py` |
| `huggingface_sample_10k.csv` | 10K | English | Sample of the file above |
| `arabic_only_transactions.csv` ★ | 10K | Arabic | `data/scripts/generate_arabic_only_dataset.py` |
| `arabic_balanced_diacritics_clean.csv` | 10K | Arabic | `data/scripts/generate_balanced_arabic_diacritics.py` |
| `mixed_arabic_english_1M.csv`, `_50k.csv` | 1M, 50K | All three | `scripts/generate_mixed_dataset.py` |
| `codeswitched_50k.csv` | 50K | Mixed | `scripts/generate_codeswitched_50k.py` |
| `complex_codeswitched_100k.csv` | 100K | Mixed | `scripts/generate_complex_dataset.py` |
| `universal_dataset.csv`, `_v2.csv` | 540K | All three | `scripts/generate_universal_dataset.py`, `_v2.py` |
| `universal_dataset_v3.csv` ★ | 150K | All three | `scripts/generate_universal_dataset_v3.py` |
| `diverse_expenses.csv` ★ | 54K | All three | `scripts/generate_diverse_dataset.py`, words in `scripts/expense_lexicon.py` |
| `realistic_conversational_dataset.csv` ★ | 50K | All three | `scripts/generate_conversational_dataset.py` |

★ used to train the final model (`scripts/train_model.py`).

The handwritten test sentences are in `tests/handwritten/`. They are never used for training.
