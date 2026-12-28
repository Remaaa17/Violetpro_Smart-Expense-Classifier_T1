"""
Train ML Models for Complex Code-Switched Dataset
Based on notebook 08_Validation_Gradio_Pipeline_Fixed.ipynb

Saves models to: models/complex_codeswitched_models/
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import joblib
import warnings
import time
import os
from pathlib import Path
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split, learning_curve
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix

# SMOTE for balancing
from imblearn.over_sampling import SMOTE
from collections import Counter

# Models
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier

try:
    from lightgbm import LGBMClassifier
    lightgbm_available = True
except ImportError:
    lightgbm_available = False
    print("  LightGBM not available - install with: pip install lightgbm")

# Configuration
DATA_FILE = 'data/raw/complex_codeswitched_100k.csv'
MODELS_DIR = 'models/complex_codeswitched_models'
REPORTS_DIR = 'reports/complex_codeswitched_results'
FIGURES_DIR = f'{REPORTS_DIR}/figures'

# Create directories
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(FIGURES_DIR, exist_ok=True)
print(f"[OK] Directories created:\n   {MODELS_DIR}\n   {REPORTS_DIR}")

def load_data():
    """Load complex code-switched dataset"""
    print("\n" + "="*70)
    print(" LOADING DATASET")
    print("="*70)
    
    df = pd.read_csv(DATA_FILE)
    print(f" Loaded: {DATA_FILE}")
    print(f"   Shape: {df.shape}")
    print(f"\n Category Distribution:")
    print(df['category'].value_counts())
    
    return df

def prepare_features(df):
    """Prepare features and encode labels"""
    print("\n" + "="*70)
    print(" PREPARING FEATURES")
    print("="*70)
    
    # Use transaction_description column for complex code-switched dataset
    X = df['transaction_description'].values
    y = df['category'].values
    
    # Encode labels
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    
    print(f" Features extracted: {len(X)} samples")
    print(f" Labels encoded: {len(le.classes_)} categories")
    print(f"   Categories: {', '.join(le.classes_)}")
    
    return X, y_encoded, le

def split_data(X, y_encoded):
    """3-way split: Train (70%), Validation (15%), Test (15%)"""
    print("\n" + "="*70)
    print("  SPLITTING DATA")
    print("="*70)
    
    # First split: 70% train, 30% temp
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y_encoded,
        test_size=0.30,
        random_state=42,
        stratify=y_encoded
    )
    
    # Second split: 15% validation, 15% test
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp,
        test_size=0.50,
        random_state=42,
        stratify=y_temp
    )
    
    print(f" Train set:      {len(X_train):6,} samples ({len(X_train)/len(X)*100:.1f}%)")
    print(f" Validation set: {len(X_val):6,} samples ({len(X_val)/len(X)*100:.1f}%)")
    print(f" Test set:       {len(X_test):6,} samples ({len(X_test)/len(X)*100:.1f}%)")
    
    return X_train, X_val, X_test, y_train, y_val, y_test

def vectorize_text(X_train, X_val, X_test):
    """TF-IDF vectorization"""
    print("\n" + "="*70)
    print(" TF-IDF VECTORIZATION")
    print("="*70)
    
    tfidf = TfidfVectorizer(
        max_features=5000,
        min_df=2,
        max_df=0.95,
        ngram_range=(1, 2)
    )
    
    X_train_tfidf = tfidf.fit_transform(X_train)
    X_val_tfidf = tfidf.transform(X_val)
    X_test_tfidf = tfidf.transform(X_test)
    
    print(f" Vocabulary size: {len(tfidf.vocabulary_):,}")
    print(f" Feature shape: {X_train_tfidf.shape}")
    
    return tfidf, X_train_tfidf, X_val_tfidf, X_test_tfidf

def apply_smote(X_train_tfidf, y_train):
    """Apply SMOTE to balance training set"""
    print("\n" + "="*70)
    print("  APPLYING SMOTE BALANCING")
    print("="*70)
    
    print(f"Before SMOTE: {len(y_train):,} samples")
    print(f"Class distribution:\n{Counter(y_train)}")
    
    smote = SMOTE(sampling_strategy='auto', random_state=42, k_neighbors=5)
    X_train_balanced, y_train_balanced = smote.fit_resample(X_train_tfidf, y_train)
    
    print(f"\n After SMOTE: {len(y_train_balanced):,} samples")
    print(f" Class distribution:\n{Counter(y_train_balanced)}")
    
    return X_train_balanced, y_train_balanced

def evaluate_model(name, model, X_train, X_val, X_test, y_train, y_val, y_test):
    """Train and evaluate model on all three sets"""
    print(f"\n{'='*70}")
    print(f" TRAINING: {name}")
    print(f"{'='*70}")
    
    # Train
    train_start = time.time()
    model.fit(X_train, y_train)
    train_time = time.time() - train_start
    
    # Predict on all sets
    y_train_pred = model.predict(X_train)
    y_val_pred = model.predict(X_val)
    y_test_pred = model.predict(X_test)
    
    # Calculate metrics
    train_acc = accuracy_score(y_train, y_train_pred) * 100
    val_acc = accuracy_score(y_val, y_val_pred) * 100
    test_acc = accuracy_score(y_test, y_test_pred) * 100
    
    train_f1 = f1_score(y_train, y_train_pred, average='weighted') * 100
    val_f1 = f1_score(y_val, y_val_pred, average='weighted') * 100
    test_f1 = f1_score(y_test, y_test_pred, average='weighted') * 100
    
    result = {
        'Model': name,
        'Train_Acc': train_acc,
        'Val_Acc': val_acc,
        'Test_Acc': test_acc,
        'Train_F1': train_f1,
        'Val_F1': val_f1,
        'Test_F1': test_f1,
        'Train_Time': train_time,
        'Overfitting': train_acc - val_acc
    }
    
    print(f" Training completed in {train_time:.2f}s")
    print(f"   Train Accuracy:      {train_acc:.2f}%")
    print(f"   Validation Accuracy: {val_acc:.2f}%")
    print(f"   Test Accuracy:       {test_acc:.2f}%")
    print(f"   Overfitting Gap:     {train_acc - val_acc:.2f}%")
    
    # Save model if validation accuracy >= 80%
    should_save = val_acc >= 80.0
    if should_save:
        print(f"    Model will be saved (validation >= 80%)")
    else:
        print(f"    Model will NOT be saved (validation < 80%)")
    
    return result, should_save

def train_all_models(X_train, X_val, X_test, y_train, y_val, y_test):
    """Train all available models"""
    print("\n" + "="*70)
    print(" TRAINING ALL MODELS")
    print("="*70)
    
    results = []
    trained_models = {}
    
    # Define models
    models = {
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
        'Naive Bayes': MultinomialNB(),
        'Linear SVM': LinearSVC(max_iter=1000, random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    }
    
    if lightgbm_available:
        models['LightGBM'] = LGBMClassifier(n_estimators=100, random_state=42, verbose=-1)
    
    # Train each model
    for name, model in models.items():
        result, should_save = evaluate_model(
            name, model, 
            X_train, X_val, X_test, 
            y_train, y_val, y_test
        )
        results.append(result)
        
        if should_save:
            trained_models[name] = model
    
    return pd.DataFrame(results), trained_models

def plot_model_comparison(results_df):
    """Plot model comparison chart"""
    print("\n" + "="*70)
    print(" GENERATING COMPARISON CHART")
    print("="*70)
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Accuracy comparison
    results_df[['Model', 'Train_Acc', 'Val_Acc', 'Test_Acc']].set_index('Model').plot(
        kind='bar', ax=axes[0], width=0.8
    )
    axes[0].set_title('Accuracy Comparison', fontsize=14, fontweight='bold')
    axes[0].set_ylabel('Accuracy (%)')
    axes[0].set_xlabel('')
    axes[0].legend(['Train', 'Validation', 'Test'])
    axes[0].grid(axis='y', alpha=0.3)
    axes[0].set_xticklabels(results_df['Model'], rotation=45, ha='right')
    
    # F1 Score comparison
    results_df[['Model', 'Train_F1', 'Val_F1', 'Test_F1']].set_index('Model').plot(
        kind='bar', ax=axes[1], width=0.8, color=['#2ecc71', '#3498db', '#e74c3c']
    )
    axes[1].set_title('F1 Score Comparison', fontsize=14, fontweight='bold')
    axes[1].set_ylabel('F1 Score (%)')
    axes[1].set_xlabel('')
    axes[1].legend(['Train', 'Validation', 'Test'])
    axes[1].grid(axis='y', alpha=0.3)
    axes[1].set_xticklabels(results_df['Model'], rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig(f'{FIGURES_DIR}/model_comparison.png', dpi=300, bbox_inches='tight')
    print(f" Saved: {FIGURES_DIR}/model_comparison.png")
    plt.close()

def save_models(trained_models, tfidf, le, results_df):
    """Save all trained models and artifacts"""
    print("\n" + "="*70)
    print(" SAVING MODELS")
    print("="*70)
    
    # Save models
    for model_name, model in trained_models.items():
        filename = f"{MODELS_DIR}/{model_name.replace(' ', '_').lower()}.pkl"
        joblib.dump(model, filename)
        print(f" Saved: {filename}")
    
    # Save vectorizer and encoder
    joblib.dump(tfidf, f'{MODELS_DIR}/tfidf_vectorizer.pkl')
    joblib.dump(le, f'{MODELS_DIR}/label_encoder.pkl')
    print(f" Saved: {MODELS_DIR}/tfidf_vectorizer.pkl")
    print(f" Saved: {MODELS_DIR}/label_encoder.pkl")
    
    # Save results CSV
    results_df.to_csv(f'{REPORTS_DIR}/model_comparison.csv', index=False)
    print(f" Saved: {REPORTS_DIR}/model_comparison.csv")
    
    print(f"\n Total models saved: {len(trained_models)}")

def generate_summary_report(results_df, trained_models):
    """Generate summary report"""
    print("\n" + "="*70)
    print(" TRAINING SUMMARY")
    print("="*70)
    
    print("\n" + results_df.to_string(index=False))
    
    # Best models
    best_val = results_df.loc[results_df['Val_Acc'].idxmax()]
    best_test = results_df.loc[results_df['Test_Acc'].idxmax()]
    
    print(f"\n Best Validation Accuracy: {best_val['Model']} ({best_val['Val_Acc']:.2f}%)")
    print(f" Best Test Accuracy: {best_test['Model']} ({best_test['Test_Acc']:.2f}%)")
    print(f"\n Average Test Accuracy: {results_df['Test_Acc'].mean():.2f}%")
    print(f" Models saved: {len(trained_models)}/{len(results_df)}")

def main():
    """Main training pipeline"""
    start_time = time.time()
    
    print("\n" + "="*70)
    print(" COMPLEX CODE-SWITCHED DATASET - MODEL TRAINING")
    print("="*70)
    print(f" Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Load data
    df = load_data()
    
    # Prepare features
    X, y_encoded, le = prepare_features(df)
    
    # Split data
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(X, y_encoded)
    
    # Vectorize
    tfidf, X_train_tfidf, X_val_tfidf, X_test_tfidf = vectorize_text(X_train, X_val, X_test)
    
    # Apply SMOTE
    X_train_balanced, y_train_balanced = apply_smote(X_train_tfidf, y_train)
    
    # Train models
    results_df, trained_models = train_all_models(
        X_train_balanced, X_val_tfidf, X_test_tfidf,
        y_train_balanced, y_val, y_test
    )
    
    # Generate comparison chart
    plot_model_comparison(results_df)
    
    # Save models
    save_models(trained_models, tfidf, le, results_df)
    
    # Summary report
    generate_summary_report(results_df, trained_models)
    
    # Total time
    total_time = time.time() - start_time
    print(f"\n{'='*70}")
    print(f" TRAINING COMPLETED")
    print(f"{'='*70}")
    print(f"  Total time: {total_time:.2f}s ({total_time/60:.1f} minutes)")
    print(f" Models saved to: {MODELS_DIR}")
    print(f" Reports saved to: {REPORTS_DIR}")

if __name__ == "__main__":
    main()
