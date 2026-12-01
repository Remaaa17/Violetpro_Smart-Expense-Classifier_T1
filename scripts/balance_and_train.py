"""
Balance imbalanced dataset using SMOTE and train models
Applies smoothing technique after TF-IDF vectorization
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from imblearn.over_sampling import SMOTE
from imblearn.combine import SMOTETomek
from collections import Counter

# Load dataset
print("Loading dataset...")
df = pd.read_csv('data/raw/codeswitched_50k.csv')

print(f"\nOriginal dataset: {len(df)} records")
print("\nClass distribution (before balancing):")
print(df['category'].value_counts())
print(f"\nClass percentages:")
print(df['category'].value_counts(normalize=True) * 100)

# Prepare data
X = df['transaction_description']
y = df['category']

# Encode labels
le = LabelEncoder()
y_encoded = le.fit_transform(y)

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
)

print(f"\nTrain set: {len(X_train)} | Test set: {len(X_test)}")

# TF-IDF Vectorization
print("\nApplying TF-IDF vectorization...")
tfidf = TfidfVectorizer(
    max_features=5000,
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.95
)

X_train_tfidf = tfidf.fit_transform(X_train)
X_test_tfidf = tfidf.transform(X_test)

print(f"TF-IDF shape: {X_train_tfidf.shape}")

# Check class distribution before SMOTE
print(f"\nClass distribution in training set (before SMOTE):")
train_dist = Counter(y_train)
for class_id, count in sorted(train_dist.items()):
    class_name = le.inverse_transform([class_id])[0]
    print(f"  {class_name:30s}: {count:5d} ({count/len(y_train)*100:5.2f}%)")

# Apply SMOTE for balancing
print("\n" + "="*60)
print("Applying SMOTE (Synthetic Minority Over-sampling)...")
print("="*60)

smote = SMOTE(
    sampling_strategy='auto',  # Balance all classes to majority class
    random_state=42,
    k_neighbors=5
)

X_train_balanced, y_train_balanced = smote.fit_resample(X_train_tfidf, y_train)

print(f"\nBalanced training set: {len(y_train_balanced)} records")

# Check class distribution after SMOTE
print(f"\nClass distribution (after SMOTE):")
balanced_dist = Counter(y_train_balanced)
for class_id, count in sorted(balanced_dist.items()):
    class_name = le.inverse_transform([class_id])[0]
    print(f"  {class_name:30s}: {count:5d} ({count/len(y_train_balanced)*100:5.2f}%)")

# Alternative: SMOTETomek (SMOTE + Tomek links for cleaning)
print("\n" + "="*60)
print("Alternative: Applying SMOTETomek (SMOTE + cleaning)...")
print("="*60)

smote_tomek = SMOTETomek(random_state=42)
X_train_smotetomek, y_train_smotetomek = smote_tomek.fit_resample(X_train_tfidf, y_train)

print(f"\nSMOTETomek balanced set: {len(y_train_smotetomek)} records")

print(f"\nClass distribution (after SMOTETomek):")
smotetomek_dist = Counter(y_train_smotetomek)
for class_id, count in sorted(smotetomek_dist.items()):
    class_name = le.inverse_transform([class_id])[0]
    print(f"  {class_name:30s}: {count:5d} ({count/len(y_train_smotetomek)*100:5.2f}%)")

# Save balanced datasets
print("\n" + "="*60)
print("Saving balanced datasets...")
print("="*60)

import joblib

# Save vectorizer and label encoder
joblib.dump(tfidf, 'models/tfidf_vectorizer_balanced.pkl')
joblib.dump(le, 'models/label_encoder_balanced.pkl')

# Save balanced training data
joblib.dump((X_train_balanced, y_train_balanced), 'models/train_data_smote.pkl')
joblib.dump((X_train_smotetomek, y_train_smotetomek), 'models/train_data_smotetomek.pkl')
joblib.dump((X_test_tfidf, y_test), 'models/test_data.pkl')

print("\nSaved files:")
print("  - models/tfidf_vectorizer_balanced.pkl")
print("  - models/label_encoder_balanced.pkl")
print("  - models/train_data_smote.pkl")
print("  - models/train_data_smotetomek.pkl")
print("  - models/test_data.pkl")

# Quick model comparison
print("\n" + "="*60)
print("Quick Model Test (Logistic Regression)")
print("="*60)

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# Train on original imbalanced data
lr_original = LogisticRegression(max_iter=1000, random_state=42)
lr_original.fit(X_train_tfidf, y_train)
y_pred_original = lr_original.predict(X_test_tfidf)
acc_original = accuracy_score(y_test, y_pred_original)

# Train on SMOTE balanced data
lr_smote = LogisticRegression(max_iter=1000, random_state=42)
lr_smote.fit(X_train_balanced, y_train_balanced)
y_pred_smote = lr_smote.predict(X_test_tfidf)
acc_smote = accuracy_score(y_test, y_pred_smote)

# Train on SMOTETomek balanced data
lr_smotetomek = LogisticRegression(max_iter=1000, random_state=42)
lr_smotetomek.fit(X_train_smotetomek, y_train_smotetomek)
y_pred_smotetomek = lr_smotetomek.predict(X_test_tfidf)
acc_smotetomek = accuracy_score(y_test, y_pred_smotetomek)

print(f"\nAccuracy Comparison:")
print(f"  Original (Imbalanced):  {acc_original*100:.2f}%")
print(f"  SMOTE Balanced:         {acc_smote*100:.2f}%")
print(f"  SMOTETomek Balanced:    {acc_smotetomek*100:.2f}%")

print("\nDetailed Report (SMOTE Balanced):")
print(classification_report(y_test, y_pred_smote, target_names=le.classes_))

print("\n" + "="*60)
print("Balancing complete!")
print("="*60)
print("\nYou can now use the balanced datasets for training:")
print("  Option 1: SMOTE (more synthetic samples)")
print("  Option 2: SMOTETomek (balanced + cleaned)")
