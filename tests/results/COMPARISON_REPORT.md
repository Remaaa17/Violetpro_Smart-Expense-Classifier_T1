# Model Comparison Report — 3 Datasets

**Generated:** 2026-12-13 15:53
**Script:** `tests/04_compare.py`

---

## Best Model per Dataset

| Dataset | Model | Train % | Val % | Test % | Gap % | Macro F1 % | Gen Score | Resp ms |
|---|---|---|---|---|---|---|---|---|
| v1 | linear_svm | 100.0 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | 11.951 |
| v2 | linear_svm | 99.95 | 99.93 | 99.89 | 0.02 | 99.89 | 99.89 | 12.404 |
| v3 | lightgbm | 99.99 | 99.89 | 99.88 | 0.1 | 99.89 | 99.89 | 90.761 |

---

## Overall Winner

**linear_svm** on dataset **v1**

| Metric | Value |
|---|---|
| Train Accuracy | 100.0% |
| Val Accuracy | 100.0% |
| Test Accuracy | 100.0% |
| Overfit Gap | 0.0% |
| Macro F1 | 100.0% |
| Generalization Score | 100.0 |
| Response Time | 11.951 ms |

---

## Full Results

| dataset   | model               |   train_acc |   val_acc |   test_acc |   overfit_gap |   macro_f1 |   weighted_f1 |   precision |   recall |   response_ms |   gen_score | smote   |   train_rows |
|:----------|:--------------------|------------:|----------:|-----------:|--------------:|-----------:|--------------:|------------:|---------:|--------------:|------------:|:--------|-------------:|
| v1        | linear_svm          |      100    |    100    |     100    |          0    |     100    |        100    |      100    |   100    |        11.951 |      100    | False   |        70000 |
| v1        | logistic_regression |      100    |    100    |     100    |          0    |     100    |        100    |      100    |   100    |         0.971 |      100    | False   |        70000 |
| v1        | naive_bayes         |      100    |    100    |     100    |          0    |     100    |        100    |      100    |   100    |         0.902 |      100    | False   |        70000 |
| v1        | lightgbm            |      100    |     99.99 |      99.99 |          0.01 |      99.99 |         99.99 |       99.99 |    99.99 |        63.604 |       99.99 | False   |        70000 |
| v2        | linear_svm          |       99.95 |     99.93 |      99.89 |          0.02 |      99.89 |         99.89 |       99.89 |    99.89 |        12.404 |       99.89 | False   |        70000 |
| v3        | lightgbm            |       99.99 |     99.89 |      99.88 |          0.1  |      99.89 |         99.88 |       99.88 |    99.88 |        90.761 |       99.89 | False   |        63350 |
| v2        | logistic_regression |       99.93 |     99.93 |      99.88 |          0    |      99.88 |         99.88 |       99.88 |    99.88 |         1.192 |       99.88 | False   |        70000 |
| v2        | lightgbm            |       99.97 |     99.93 |      99.87 |          0.04 |      99.87 |         99.87 |       99.87 |    99.87 |        92.41  |       99.87 | False   |        70000 |
| v3        | linear_svm          |       99.96 |     99.83 |      99.86 |          0.13 |      99.87 |         99.86 |       99.86 |    99.86 |        11.25  |       99.87 | False   |        63350 |
| v3        | logistic_regression |       99.94 |     99.78 |      99.83 |          0.16 |      99.85 |         99.83 |       99.83 |    99.83 |         0.817 |       99.85 | False   |        63350 |
| v2        | naive_bayes         |       99.7  |     99.71 |      99.56 |         -0.01 |      99.56 |         99.56 |       99.56 |    99.56 |         0.987 |       99.56 | False   |        70000 |
| v3        | naive_bayes         |       99.74 |     99.37 |      99.45 |          0.37 |      99.44 |         99.45 |       99.45 |    99.45 |         0.857 |       99.44 | False   |        63350 |

---

## Charts

| File | Description |
|---|---|
| `01_test_accuracy.png` | Test accuracy per model per dataset |
| `02_overfit_gap.png` | Overfitting gap heatmap |
| `03_macro_f1.png` | Macro F1 heatmap |
| `04_generalization_ranking.png` | Top models by gen score |
| `05_train_val_test.png` | Train/Val/Test all combinations |
| `06_per_language.png` | Winner accuracy by language × category |
| `07_winner_confusion.png` | Winner confusion matrix |