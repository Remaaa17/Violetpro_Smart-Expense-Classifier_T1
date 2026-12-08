# Complete Model Audit Report

**Date:** 2026-12-07 23:21  
**Models tested:** 31  
**Test cases:** 15 per language (45 total, gold labels)

## Comparison Factors
- Accuracy per language (English / Arabic / Code-Switched) on gold test set
- Average inference time (ms)
- File size (KB)
- Reported training accuracy
- Lineage: creator script/notebook, training dataset, creation date
- Load compatibility with current vectorizer/encoder

## Results

| Model | Dir | Size KB | Modified | Created By | Trained On | Train Acc | EN % | AR % | MX % | Overall % | Avg ms | Status | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| best_model_tuned.joblib | legacy_models | 65.0 | 2026-12-01 | 01_Complete_ML_Pipeline.ipynb / train_complete_pipeline.py | huggingface_sample_10k.csv (10k, 10 cats) | 97.52 | - | - | - | - | - | INCOMPATIBLE | ARCHIVE (unusable) |
| final_expense_classifier.joblib | legacy_models | 65.0 | 2026-12-01 | 01_Complete_ML_Pipeline.ipynb / train_complete_pipeline.py | huggingface_sample_10k.csv | 97.52 | - | - | - | - | - | INCOMPATIBLE | ARCHIVE (unusable) |
| arabic_expense_classifier.joblib | arabic_models | 177.9 | 2026-12-01 | 02_Arabic_ML_Pipeline.ipynb / train_arabic_pipeline.py | arabic_only_transactions.csv (8k train) | 96.6 | - | - | - | - | - | INCOMPATIBLE | ARCHIVE (unusable) |
| arabic_balanced_classifier.joblib | arabic_models | 67.2 | 2026-12-01 | 02_Arabic_ML_Pipeline.ipynb + generate_balanced_arabic_diacritics.py | arabic_balanced_diacritics_clean.csv (10k) | 100.0 | 13.3 | 46.7 | 60.0 | 40.0 | 1.469 | OK | ARCHIVE (poor accuracy) |
| full_dataset_logistic_regression.joblib | production | 391.6 | 2026-12-01 | 05_Advanced_Full_Dataset_Pipeline.ipynb | huggingface_full_dataset.csv (211MB) | 98.41 | 73.3 | 13.3 | 53.3 | 46.7 | 1.5 | OK | ARCHIVE (poor accuracy) |
| full_dataset_naive_bayes.joblib | production | 782.2 | 2026-12-01 | 05_Advanced_Full_Dataset_Pipeline.ipynb | huggingface_full_dataset.csv | 98.23 | 73.3 | 13.3 | 60.0 | 48.9 | 1.673 | OK | ARCHIVE (poor accuracy) |
| full_dataset_lightgbm.joblib | production | 1533.7 | 2026-12-01 | 05_Advanced_Full_Dataset_Pipeline.ipynb | huggingface_full_dataset.csv | 97.9 | 53.3 | 13.3 | 46.7 | 37.8 | 30.507 | OK | ARCHIVE (poor accuracy) |
| full_dataset_linear_svm.joblib | backup_filtered | 391.5 | 2026-12-01 | 05_Advanced_Full_Dataset_Pipeline + filter_models_smart.py | huggingface_full_dataset.csv | 98.43 | 73.3 | 13.3 | 60.0 | 48.9 | 1.57 | OK | ARCHIVE (poor accuracy) |
| full_dataset_gradient_boosting.joblib | backup_filtered | 3213.0 | 2026-12-01 | 05_Advanced_Full_Dataset_Pipeline + filter_models_smart.py | huggingface_full_dataset.csv | 97.8 | 66.7 | 13.3 | 53.3 | 44.4 | 3.784 | OK | ARCHIVE (poor accuracy) |
| full_dataset_xgboost.joblib | backup_filtered | 606.6 | 2026-12-01 | 05_Advanced_Full_Dataset_Pipeline + filter_models_smart.py | huggingface_full_dataset.csv | 97.95 | 46.7 | 13.3 | 46.7 | 35.6 | 3.204 | OK | ARCHIVE (poor accuracy) |
| full_dataset_voting_classifier.joblib | backup_filtered | 194057.8 | 2026-12-01 | 05_Advanced_Full_Dataset_Pipeline + auto_filter_top3.py | huggingface_full_dataset.csv | 98.5 | 73.3 | 13.3 | 53.3 | 46.7 | 69.507 | OK | ARCHIVE (poor accuracy) |
| full_dataset_soft_voting_classifier.joblib | backup_filtered | 194448.7 | 2026-12-01 | 05_Advanced_Full_Dataset_Pipeline + auto_filter_top3.py | huggingface_full_dataset.csv | 98.55 | 66.7 | 13.3 | 53.3 | 44.4 | 66.859 | OK | ARCHIVE (poor accuracy) |
| mixed_logistic_regression.joblib | mixed_models/filtered | 130.2 | 2026-12-01 | 06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py | mixed_arabic_english_50k/1M.csv | - | 86.7 | 46.7 | 73.3 | 68.9 | 1.557 | OK | ARCHIVE (poor accuracy) |
| mixed_naive_bayes.joblib | mixed_models/filtered | 259.3 | 2026-12-01 | 06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py | mixed_arabic_english_50k/1M.csv | - | 86.7 | 20.0 | 66.7 | 57.8 | 1.502 | OK | ARCHIVE (poor accuracy) |
| mixed_linear_svm.joblib | mixed_models/filtered | 130.0 | 2026-12-01 | 06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py | mixed_arabic_english_50k/1M.csv | - | 80.0 | 40.0 | 73.3 | 64.4 | 1.44 | OK | ARCHIVE (poor accuracy) |
| mixed_random_forest.joblib | mixed_models/filtered | 1038.6 | 2026-12-01 | 06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py | mixed_arabic_english_50k/1M.csv | - | 53.3 | 40.0 | 40.0 | 44.4 | 63.748 | OK | ARCHIVE (poor accuracy) |
| mixed_lightgbm.joblib | mixed_models/filtered | 1364.3 | 2026-12-01 | 06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py | mixed_arabic_english_50k/1M.csv | - | 46.7 | 33.3 | 46.7 | 42.2 | 14.881 | OK | ARCHIVE (poor accuracy) |
| mixed_xgboost.joblib | mixed_models/filtered | 813.5 | 2026-12-01 | 06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py | mixed_arabic_english_50k/1M.csv | - | 26.7 | 20.0 | 26.7 | 24.4 | 3.252 | OK | ARCHIVE (poor accuracy) |
| mixed_catboost.joblib | mixed_models/filtered | 314.8 | 2026-12-01 | 06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py | mixed_arabic_english_50k/1M.csv | - | 46.7 | 26.7 | 26.7 | 33.3 | 10.687 | OK | ARCHIVE (poor accuracy) |
| mixed_bagging_classifier.joblib | mixed_models/filtered | 1630.2 | 2026-12-01 | 06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py | mixed_arabic_english_50k/1M.csv | - | 40.0 | 40.0 | 26.7 | 35.6 | 347.786 | OK | ARCHIVE (poor accuracy) |
| mixed_voting_classifier.joblib | mixed_models/filtered | 520.0 | 2026-12-01 | 06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py | mixed_arabic_english_50k/1M.csv | - | 80.0 | 46.7 | 73.3 | 66.7 | 2.947 | OK | ARCHIVE (poor accuracy) |
| mixed_soft_voting_classifier.joblib | mixed_models/filtered | 390.1 | 2026-12-01 | 06_Mixed_Arabic_English_ML_Pipeline + balance_and_train.py | mixed_arabic_english_50k/1M.csv | - | 80.0 | 46.7 | 66.7 | 64.4 | 3.163 | OK | ARCHIVE (poor accuracy) |
| naive_bayes.pkl | complex_codeswitched_models | 99.9 | 2026-12-03 | scripts/train_complex_codeswitched_models.py | complex_codeswitched_100k.csv (SMOTE 138k) | 83.21 | 80.0 | 40.0 | 60.0 | 60.0 | 1.449 | OK | ARCHIVE (poor accuracy) |
| logistic_regression.pkl | complex_codeswitched_models | 50.4 | 2026-12-03 | scripts/train_complex_codeswitched_models.py | complex_codeswitched_100k.csv | 82.32 | 80.0 | 26.7 | 53.3 | 53.3 | 1.466 | OK | ARCHIVE (poor accuracy) |
| linear_svm.pkl | complex_codeswitched_models | 50.3 | 2026-12-03 | scripts/train_complex_codeswitched_models.py | complex_codeswitched_100k.csv | 82.37 | 73.3 | 33.3 | 66.7 | 57.8 | 1.371 | OK | ARCHIVE (poor accuracy) |
| random_forest.pkl | complex_codeswitched_models | 6672.3 | 2026-12-03 | scripts/train_complex_codeswitched_models.py | complex_codeswitched_100k.csv | 82.52 | 46.7 | 13.3 | 20.0 | 26.7 | 65.674 | OK | ARCHIVE (poor accuracy) |
| lightgbm.pkl | complex_codeswitched_models | 2517.2 | 2026-12-03 | scripts/train_complex_codeswitched_models.py | complex_codeswitched_100k.csv | 82.61 | 26.7 | 6.7 | 20.0 | 17.8 | 56.166 | OK | ARCHIVE (poor accuracy) |
| logistic_regression.pkl | validation_models | 105.8 | 2026-12-01 | 08_Validation_Gradio_Pipeline_Fixed.ipynb | codeswitched validation split | 97.2 | 93.3 | 46.7 | 80.0 | 73.3 | 1.53 | OK | KEEP (backup) |
| naive_bayes.pkl | validation_models | 210.5 | 2026-12-01 | 08_Validation_Gradio_Pipeline_Fixed.ipynb | codeswitched validation split | 96.5 | 93.3 | 46.7 | 93.3 | 77.8 | 1.369 | OK | KEEP (backup) |
| linear_svm.pkl | validation_models | 105.7 | 2026-12-01 | 08_Validation_Gradio_Pipeline_Fixed.ipynb | codeswitched validation split | 96.8 | 93.3 | 53.3 | 86.7 | 77.8 | 1.411 | OK | KEEP (backup) |
| lightgbm.pkl | validation_models | 885.7 | 2026-12-01 | 08_Validation_Gradio_Pipeline_Fixed.ipynb | codeswitched validation split | 96.9 | 86.7 | 46.7 | 53.3 | 62.2 | 11.627 | OK | ARCHIVE (poor accuracy) |

## Models to Archive

- `models/legacy_models/best_model_tuned.joblib` - ARCHIVE (unusable) (INCOMPATIBLE)
- `models/legacy_models/final_expense_classifier.joblib` - ARCHIVE (unusable) (INCOMPATIBLE)
- `models/arabic_models/arabic_expense_classifier.joblib` - ARCHIVE (unusable) (INCOMPATIBLE)
- `models/arabic_models/arabic_balanced_classifier.joblib` - ARCHIVE (poor accuracy) (40.0)
- `models/production/full_dataset_logistic_regression.joblib` - ARCHIVE (poor accuracy) (46.7)
- `models/production/full_dataset_naive_bayes.joblib` - ARCHIVE (poor accuracy) (48.9)
- `models/production/full_dataset_lightgbm.joblib` - ARCHIVE (poor accuracy) (37.8)
- `models/backup_filtered/full_dataset_linear_svm.joblib` - ARCHIVE (poor accuracy) (48.9)
- `models/backup_filtered/full_dataset_gradient_boosting.joblib` - ARCHIVE (poor accuracy) (44.4)
- `models/backup_filtered/full_dataset_xgboost.joblib` - ARCHIVE (poor accuracy) (35.6)
- `models/backup_filtered/full_dataset_voting_classifier.joblib` - ARCHIVE (poor accuracy) (46.7)
- `models/backup_filtered/full_dataset_soft_voting_classifier.joblib` - ARCHIVE (poor accuracy) (44.4)
- `models/mixed_models/filtered/mixed_logistic_regression.joblib` - ARCHIVE (poor accuracy) (68.9)
- `models/mixed_models/filtered/mixed_naive_bayes.joblib` - ARCHIVE (poor accuracy) (57.8)
- `models/mixed_models/filtered/mixed_linear_svm.joblib` - ARCHIVE (poor accuracy) (64.4)
- `models/mixed_models/filtered/mixed_random_forest.joblib` - ARCHIVE (poor accuracy) (44.4)
- `models/mixed_models/filtered/mixed_lightgbm.joblib` - ARCHIVE (poor accuracy) (42.2)
- `models/mixed_models/filtered/mixed_xgboost.joblib` - ARCHIVE (poor accuracy) (24.4)
- `models/mixed_models/filtered/mixed_catboost.joblib` - ARCHIVE (poor accuracy) (33.3)
- `models/mixed_models/filtered/mixed_bagging_classifier.joblib` - ARCHIVE (poor accuracy) (35.6)
- `models/mixed_models/filtered/mixed_voting_classifier.joblib` - ARCHIVE (poor accuracy) (66.7)
- `models/mixed_models/filtered/mixed_soft_voting_classifier.joblib` - ARCHIVE (poor accuracy) (64.4)
- `models/complex_codeswitched_models/naive_bayes.pkl` - ARCHIVE (poor accuracy) (60.0)
- `models/complex_codeswitched_models/logistic_regression.pkl` - ARCHIVE (poor accuracy) (53.3)
- `models/complex_codeswitched_models/linear_svm.pkl` - ARCHIVE (poor accuracy) (57.8)
- `models/complex_codeswitched_models/random_forest.pkl` - ARCHIVE (poor accuracy) (26.7)
- `models/complex_codeswitched_models/lightgbm.pkl` - ARCHIVE (poor accuracy) (17.8)
- `models/validation_models/lightgbm.pkl` - ARCHIVE (poor accuracy) (62.2)

## Models to Keep

- `models/validation_models/logistic_regression.pkl` - Overall 73.3%
- `models/validation_models/naive_bayes.pkl` - Overall 77.8%
- `models/validation_models/linear_svm.pkl` - Overall 77.8%