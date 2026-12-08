"""
Arabic ML Pipeline - Train Arabic Expense Classifier
Implements Arabic text processing with TF-IDF and GridSearchCV

Based on: notebooks/02_Arabic_ML_Pipeline.ipynb
"""

import pandas as pd
import numpy as np
import re
import time
import os
import json
import joblib
import warnings
from datetime import datetime

from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    classification_report, confusion_matrix
)

# Settings
warnings.filterwarnings('ignore')
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

# Create directories
os.makedirs('models', exist_ok=True)
os.makedirs('reports', exist_ok=True)


def preprocess_arabic_text(text):
    """
    Preprocess Arabic text
    - Normalize Arabic characters
    - Remove diacritics
    - Remove extra spaces
    """
    if pd.isna(text):
        return ""
    
    text = str(text)
    
    # Normalize Arabic characters
    text = re.sub('[إأآا]', 'ا', text)
    text = re.sub('ى', 'ي', text)
    text = re.sub('ؤ', 'و', text)
    text = re.sub('ئ', 'ي', text)
    text = re.sub('ة', 'ه', text)
    
    # Remove Arabic diacritics (tashkeel)
    arabic_diacritics = re.compile("""
                             ّ    | # Tashdid
                             َ    | # Fatha
                             ً    | # Tanwin Fath
                             ُ    | # Damma
                             ٌ    | # Tanwin Damm
                             ِ    | # Kasra
                             ٍ    | # Tanwin Kasr
                             ْ    | # Sukun
                             ـ     # Tatwil/Kashida
                         """, re.VERBOSE)
    text = re.sub(arabic_diacritics, '', text)
    
    # Remove non-Arabic characters (keep only Arabic letters and spaces)
    text = re.sub(r'[^\u0600-\u06FF\s]', ' ', text)
    
    # Remove extra spaces
    text = ' '.join(text.split())
    
    return text.strip()


def load_arabic_dataset():
    """Load Arabic-only dataset"""
    print("="*70)
    print("ARABIC ML PIPELINE - DATASET LOADING")
    print("="*70)
    
    # Try multiple possible paths
    possible_paths = [
        'data/raw/arabic_only_transactions.csv',
        '../data/raw/arabic_only_transactions.csv',
        'data/arabic_only_transactions.csv'
    ]
    
    df = None
    for path in possible_paths:
        if os.path.exists(path):
            print(f" Loading from: {path}")
            df = pd.read_csv(path)
            break
    
    if df is None:
        raise FileNotFoundError(
            "Could not find arabic_only_transactions.csv\n"
            "Please run: python data/scripts/generate_arabic_only_dataset.py"
        )
    
    print(f" Loaded {len(df):,} records")
    print(f" Columns: {df.columns.tolist()}")
    print(f" Categories: {df['category'].nunique()}")
    
    # Rename column if needed
    if 'transaction_description' in df.columns:
        df = df.rename(columns={'transaction_description': 'transaction'})
    elif 'transaction' not in df.columns:
        raise ValueError("Dataset must have 'transaction' or 'transaction_description' column")
    
    return df


def explore_data(df):
    """Exploratory Data Analysis"""
    print("\n" + "="*70)
    print("EXPLORATORY DATA ANALYSIS")
    print("="*70)
    
    print(f"\nDataset Info:")
    print(f"  Total records: {len(df):,}")
    print(f"  Missing values: {df.isnull().sum().sum()}")
    print(f"  Categories: {df['category'].nunique()}")
    print(f"  Unique transactions: {df['transaction'].nunique():,}")
    
    print(f"\nCategory Distribution:")
    for cat, count in df['category'].value_counts().items():
        pct = (count / len(df)) * 100
        print(f"  {cat:35s}: {count:5,} ({pct:5.1f}%)")
    
    print(f"\nText Statistics:")
    df['text_length'] = df['transaction'].str.len()
    print(f"  Avg length: {df['text_length'].mean():.1f} characters")
    print(f"  Min length: {df['text_length'].min()}")
    print(f"  Max length: {df['text_length'].max()}")
    
    print(f"\nSample Transactions:")
    for i in range(min(5, len(df))):
        print(f"  • {df['transaction'].iloc[i]}")
        print(f"    Category: {df['category'].iloc[i]}")


def preprocess_data(df):
    """Preprocess Arabic text"""
    print("\n" + "="*70)
    print("TEXT PREPROCESSING")
    print("="*70)
    
    print(" Preprocessing Arabic text...")
    df['processed'] = df['transaction'].apply(preprocess_arabic_text)
    
    print(f"\nPreprocessing Examples:")
    for i in range(min(3, len(df))):
        print(f"  Original : {df['transaction'].iloc[i]}")
        print(f"  Processed: {df['processed'].iloc[i]}")
        print()
    
    # Remove empty strings
    df = df[df['processed'].str.strip() != ''].copy()
    print(f" Removed empty strings. Remaining: {len(df):,} records")
    
    return df


def split_data(df):
    """Split into train/validation/test sets"""
    print("\n" + "="*70)
    print("DATA SPLITTING")
    print("="*70)
    
    X = df['processed']
    y = df['category']
    
    # 70/15/15 split
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.30, random_state=RANDOM_STATE, stratify=y
    )
    
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50, random_state=RANDOM_STATE, stratify=y_temp
    )
    
    print(f" Dataset Split:")
    print(f"  Training  : {len(X_train):5,} ({len(X_train)/len(X)*100:.1f}%)")
    print(f"  Validation: {len(X_val):5,} ({len(X_val)/len(X)*100:.1f}%)")
    print(f"  Test      : {len(X_test):5,} ({len(X_test)/len(X)*100:.1f}%)")
    
    return X_train, X_val, X_test, y_train, y_val, y_test


def train_baseline_models(X_train, X_test, y_train, y_test):
    """Train baseline models"""
    print("\n" + "="*70)
    print("BASELINE MODEL TRAINING")
    print("="*70)
    
    models = {
        'Logistic Regression': Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=3000,
                ngram_range=(1, 2),
                min_df=2,
                analyzer='word'
            )),
            ('clf', LogisticRegression(
                max_iter=1000,
                random_state=RANDOM_STATE,
                n_jobs=-1
            ))
        ]),
        'Naive Bayes': Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=3000,
                ngram_range=(1, 2),
                min_df=2,
                analyzer='word'
            )),
            ('clf', MultinomialNB())
        ]),
        'Linear SVM': Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=3000,
                ngram_range=(1, 2),
                min_df=2,
                analyzer='word'
            )),
            ('clf', LinearSVC(
                max_iter=1000,
                random_state=RANDOM_STATE
            ))
        ])
    }
    
    results = []
    
    for name, pipeline in models.items():
        print(f"\n Training {name}...")
        
        start_time = time.time()
        pipeline.fit(X_train, y_train)
        training_time = time.time() - start_time
        
        y_pred = pipeline.predict(X_test)
        
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        rec = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        
        results.append({
            'Model': name,
            'Accuracy': acc,
            'Precision': prec,
            'Recall': rec,
            'F1-Score': f1,
            'Time (s)': training_time
        })
        
        print(f"   {name}: Accuracy={acc:.4f}, F1={f1:.4f}, Time={training_time:.2f}s")
    
    results_df = pd.DataFrame(results).sort_values('Accuracy', ascending=False)
    
    print("\n" + "="*70)
    print("BASELINE RESULTS")
    print("="*70)
    print(results_df.to_string(index=False))
    
    results_df.to_csv('reports/arabic_baseline_results.csv', index=False)
    print("\n Results saved to: reports/arabic_baseline_results.csv")
    
    return results_df, models


def hyperparameter_tuning(best_model_name, models, X_train, X_val, y_train, y_val):
    """GridSearchCV for hyperparameter tuning"""
    print("\n" + "="*70)
    print(f"HYPERPARAMETER TUNING - {best_model_name}")
    print("="*70)
    
    base_pipeline = models[best_model_name]
    
    # Define parameter grid based on model
    if best_model_name == 'Logistic Regression':
        param_grid = {
            'tfidf__max_features': [2000, 3000, 5000],
            'tfidf__ngram_range': [(1, 1), (1, 2), (1, 3)],
            'tfidf__min_df': [1, 2, 3],
            'clf__C': [0.1, 1.0, 10.0],
            'clf__penalty': ['l2']
        }
    elif best_model_name == 'Linear SVM':
        param_grid = {
            'tfidf__max_features': [2000, 3000, 5000],
            'tfidf__ngram_range': [(1, 1), (1, 2), (1, 3)],
            'tfidf__min_df': [1, 2, 3],
            'clf__C': [0.1, 1.0, 10.0]
        }
    else:  # Naive Bayes
        param_grid = {
            'tfidf__max_features': [2000, 3000, 5000],
            'tfidf__ngram_range': [(1, 1), (1, 2), (1, 3)],
            'tfidf__min_df': [1, 2, 3],
            'clf__alpha': [0.1, 0.5, 1.0]
        }
    
    print(f" Parameter grid: {len(param_grid)} parameters")
    print(f" Total combinations: ~{3**len(param_grid)} (approximate)")
    
    grid_search = GridSearchCV(
        base_pipeline,
        param_grid,
        cv=3,
        scoring='accuracy',
        n_jobs=-1,
        verbose=1
    )
    
    print("\n Starting GridSearchCV...")
    start_time = time.time()
    grid_search.fit(X_train, y_train)
    tuning_time = time.time() - start_time
    
    print(f"\n GridSearchCV completed in {tuning_time:.2f}s")
    print(f"\n Best Parameters:")
    for param, value in grid_search.best_params_.items():
        print(f"  {param}: {value}")
    
    print(f"\n Best CV Score: {grid_search.best_score_:.4f}")
    
    # Evaluate on validation set
    best_model = grid_search.best_estimator_
    val_score = best_model.score(X_val, y_val)
    
    print(f" Validation Accuracy: {val_score:.4f}")
    
    return best_model, grid_search.best_params_, val_score


def final_evaluation(model, X_test, y_test, model_name):
    """Final model evaluation"""
    print("\n" + "="*70)
    print("FINAL MODEL EVALUATION")
    print("="*70)
    
    y_pred = model.predict(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
    rec = recall_score(y_test, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
    
    print(f"\n Test Set Performance:")
    print(f"  Accuracy : {acc:.4f}")
    print(f"  Precision: {prec:.4f}")
    print(f"  Recall   : {rec:.4f}")
    print(f"  F1-Score : {f1:.4f}")
    
    print(f"\n Classification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))
    
    # Save results
    metrics = {
        'model': model_name,
        'test_accuracy': float(acc),
        'test_precision': float(prec),
        'test_recall': float(rec),
        'test_f1_score': float(f1),
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    return metrics


def save_model(model, metrics, best_params):
    """Save trained model and metadata"""
    print("\n" + "="*70)
    print("SAVING MODEL")
    print("="*70)
    
    # Save model
    model_path = 'models/arabic_expense_classifier.joblib'
    joblib.dump(model, model_path)
    print(f" Model saved: {model_path}")
    
    # Save metadata
    metadata = {
        'model_name': metrics['model'],
        'test_metrics': metrics,
        'best_parameters': best_params,
        'categories': list(model.classes_),
        'random_state': RANDOM_STATE,
        'language': 'Arabic',
        'preprocessing': 'Arabic text normalization + diacritics removal'
    }
    
    metadata_path = 'models/arabic_model_metadata.json'
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print(f" Metadata saved: {metadata_path}")
    
    # Save model info report
    report_lines = []
    report_lines.append("="*70)
    report_lines.append("ARABIC EXPENSE CLASSIFIER - MODEL INFO")
    report_lines.append("="*70)
    report_lines.append(f"Training Date: {metrics['timestamp']}")
    report_lines.append(f"Model Type: {metrics['model']}")
    report_lines.append(f"Language: Arabic (MSA + Egyptian Colloquial)")
    report_lines.append("")
    report_lines.append("Test Performance:")
    report_lines.append(f"  Accuracy : {metrics['test_accuracy']:.4f}")
    report_lines.append(f"  Precision: {metrics['test_precision']:.4f}")
    report_lines.append(f"  Recall   : {metrics['test_recall']:.4f}")
    report_lines.append(f"  F1-Score : {metrics['test_f1_score']:.4f}")
    report_lines.append("")
    report_lines.append("Best Hyperparameters:")
    for param, value in best_params.items():
        report_lines.append(f"  {param}: {value}")
    report_lines.append("")
    report_lines.append(f"Categories: {len(model.classes_)}")
    for i, cat in enumerate(model.classes_, 1):
        report_lines.append(f"  {i}. {cat}")
    report_lines.append("="*70)
    
    report_path = 'reports/arabic_model_info.txt'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f" Report saved: {report_path}")


def test_predictions(model):
    """Test model with example predictions"""
    print("\n" + "="*70)
    print("TESTING PREDICTIONS")
    print("="*70)
    
    test_examples = [
        "شراء مواد غذائية من السوبرماركت",
        "ركبت المترو",
        "اشتريت من المول",
        "دفعت فاتورة الكهرباء",
        "كشف عند الدكتور",
        "راتب الشهر"
    ]
    
    print("\n Sample Predictions:")
    for text in test_examples:
        processed = preprocess_arabic_text(text)
        prediction = model.predict([processed])[0]
        proba = model.predict_proba([processed])[0]
        confidence = max(proba)
        
        print(f"\n  Text: {text}")
        print(f"  Category: {prediction}")
        print(f"  Confidence: {confidence:.2%}")


def main():
    """Main pipeline execution"""
    print("\n" + "="*70)
    print("ARABIC EXPENSE CLASSIFIER - ML PIPELINE")
    print("="*70)
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    overall_start = time.time()
    
    # 1. Load data
    df = load_arabic_dataset()
    
    # 2. EDA
    explore_data(df)
    
    # 3. Preprocess
    df = preprocess_data(df)
    
    # 4. Split data
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(df)
    
    # 5. Train baseline models
    results_df, models = train_baseline_models(X_train, X_test, y_train, y_test)
    
    # 6. Hyperparameter tuning
    best_model_name = results_df.iloc[0]['Model']
    tuned_model, best_params, val_score = hyperparameter_tuning(
        best_model_name, models, X_train, X_val, y_train, y_val
    )
    
    # 7. Final evaluation
    metrics = final_evaluation(tuned_model, X_test, y_test, best_model_name)
    
    # 8. Save model
    save_model(tuned_model, metrics, best_params)
    
    # 9. Test predictions
    test_predictions(tuned_model)
    
    # Summary
    total_time = time.time() - overall_start
    
    print("\n" + "="*70)
    print("PIPELINE COMPLETE!")
    print("="*70)
    print(f" Best Model: {best_model_name}")
    print(f" Test Accuracy: {metrics['test_accuracy']:.4f}")
    print(f" Test F1-Score: {metrics['test_f1_score']:.4f}")
    print(f" Total Time: {total_time:.2f}s ({total_time/60:.1f} minutes)")
    print(f" Model saved: models/arabic_expense_classifier.joblib")
    print(f" Reports saved: reports/")
    print("="*70)


if __name__ == "__main__":
    main()
