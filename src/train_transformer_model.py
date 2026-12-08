"""
Transformer Model Training - Bonus Feature
Uses pre-trained transformer model from Hugging Face for expense classification

Based on: notebooks/03_Transformer_Model_Bonus.ipynb
Model: maaz-zaidi/transaction-classifier-minilm
"""

import pandas as pd
import numpy as np
import time
import os
import json
import warnings
from datetime import datetime

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments,
    pipeline
)
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    classification_report,
    confusion_matrix
)
import torch

# Settings
warnings.filterwarnings('ignore')
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)
torch.manual_seed(RANDOM_STATE)

# Model configuration
MODEL_NAME = "maaz-zaidi/transaction-classifier-minilm"
MAX_LENGTH = 128
BATCH_SIZE = 16
NUM_EPOCHS = 3
LEARNING_RATE = 2e-5

# Create directories
os.makedirs('models/transformer', exist_ok=True)
os.makedirs('reports', exist_ok=True)


def load_dataset(sample_size=None):
    """Load Hugging Face dataset"""
    print("="*70)
    print("TRANSFORMER MODEL TRAINING")
    print("="*70)
    print(f"Model: {MODEL_NAME}")
    print("="*70)
    
    # Try multiple paths
    possible_paths = [
        'data/raw/huggingface_full_dataset.csv',
        '../data/raw/huggingface_full_dataset.csv',
        'data/huggingface_sample_10k.csv',
        'data/raw/huggingface_sample_10k.csv'
    ]
    
    df = None
    for path in possible_paths:
        if os.path.exists(path):
            print(f" Loading from: {path}")
            if sample_size:
                df = pd.read_csv(path, nrows=sample_size)
            else:
                df = pd.read_csv(path)
            break
    
    if df is None:
        raise FileNotFoundError("Could not find dataset file")
    
    print(f" Loaded {len(df):,} records")
    print(f" Columns: {df.columns.tolist()}")
    
    return df


def prepare_data(df):
    """Prepare data for transformer model"""
    print("\n" + "="*70)
    print("DATA PREPARATION")
    print("="*70)
    
    # Check required columns
    if 'transaction_description' not in df.columns:
        raise ValueError("Dataset must have 'transaction_description' column")
    
    if 'category' not in df.columns:
        raise ValueError("Dataset must have 'category' column")
    
    # Remove any NaN values
    df = df.dropna(subset=['transaction_description', 'category']).copy()
    
    # Create label mapping
    categories = sorted(df['category'].unique())
    label2id = {label: idx for idx, label in enumerate(categories)}
    id2label = {idx: label for label, idx in label2id.items()}
    
    # Add numeric labels
    df['label'] = df['category'].map(label2id)
    
    print(f" Categories: {len(categories)}")
    print(f" Label mapping created")
    
    # Show category distribution
    print(f"\n Category Distribution:")
    for cat, count in df['category'].value_counts().items():
        pct = (count / len(df)) * 100
        print(f"  {cat:35s}: {count:6,} ({pct:5.1f}%)")
    
    return df, label2id, id2label


def split_data(df):
    """Split data into train/val/test"""
    print("\n" + "="*70)
    print("DATA SPLITTING")
    print("="*70)
    
    # 70/15/15 split
    train_df, temp_df = train_test_split(
        df, test_size=0.30, random_state=RANDOM_STATE, stratify=df['label']
    )
    
    val_df, test_df = train_test_split(
        temp_df, test_size=0.50, random_state=RANDOM_STATE, stratify=temp_df['label']
    )
    
    print(f" Training  : {len(train_df):6,} ({len(train_df)/len(df)*100:.1f}%)")
    print(f" Validation: {len(val_df):6,} ({len(val_df)/len(df)*100:.1f}%)")
    print(f" Test      : {len(test_df):6,} ({len(test_df)/len(df)*100:.1f}%)")
    
    return train_df, val_df, test_df


def tokenize_data(train_df, val_df, test_df, tokenizer):
    """Tokenize text data"""
    print("\n" + "="*70)
    print("TOKENIZATION")
    print("="*70)
    
    print(f" Tokenizing with max_length={MAX_LENGTH}...")
    
    def tokenize_function(texts):
        return tokenizer(
            texts.tolist(),
            padding='max_length',
            truncation=True,
            max_length=MAX_LENGTH,
            return_tensors='pt'
        )
    
    print("  Tokenizing training data...")
    train_encodings = tokenize_function(train_df['transaction_description'])
    
    print("  Tokenizing validation data...")
    val_encodings = tokenize_function(val_df['transaction_description'])
    
    print("  Tokenizing test data...")
    test_encodings = tokenize_function(test_df['transaction_description'])
    
    print(" Tokenization complete!")
    
    return train_encodings, val_encodings, test_encodings


class TransactionDataset(torch.utils.data.Dataset):
    """Custom Dataset for transactions"""
    
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels
    
    def __getitem__(self, idx):
        item = {key: val[idx] for key, val in self.encodings.items()}
        item['labels'] = torch.tensor(self.labels[idx])
        return item
    
    def __len__(self):
        return len(self.labels)


def compute_metrics(pred):
    """Compute metrics for evaluation"""
    labels = pred.label_ids
    preds = pred.predictions.argmax(-1)
    
    precision, recall, f1, _ = precision_recall_fscore_support(
        labels, preds, average='weighted', zero_division=0
    )
    acc = accuracy_score(labels, preds)
    
    return {
        'accuracy': acc,
        'f1': f1,
        'precision': precision,
        'recall': recall
    }


def train_model(train_dataset, val_dataset, model, id2label):
    """Train transformer model"""
    print("\n" + "="*70)
    print("MODEL TRAINING")
    print("="*70)
    
    training_args = TrainingArguments(
        output_dir='models/transformer/checkpoints',
        num_train_epochs=NUM_EPOCHS,
        per_device_train_batch_size=BATCH_SIZE,
        per_device_eval_batch_size=BATCH_SIZE,
        learning_rate=LEARNING_RATE,
        weight_decay=0.01,
        eval_strategy='epoch',
        save_strategy='epoch',
        load_best_model_at_end=True,
        metric_for_best_model='accuracy',
        logging_steps=100,
        save_total_limit=2,
        seed=RANDOM_STATE
    )
    
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        compute_metrics=compute_metrics
    )
    
    print(f" Training configuration:")
    print(f"  Epochs: {NUM_EPOCHS}")
    print(f"  Batch size: {BATCH_SIZE}")
    print(f"  Learning rate: {LEARNING_RATE}")
    print(f"  Training samples: {len(train_dataset):,}")
    print(f"  Validation samples: {len(val_dataset):,}")
    
    print("\n Starting training...")
    start_time = time.time()
    
    train_result = trainer.train()
    
    training_time = time.time() - start_time
    
    print(f"\n Training completed in {training_time:.2f}s ({training_time/60:.1f} minutes)")
    print(f" Training loss: {train_result.training_loss:.4f}")
    
    return trainer


def evaluate_model(trainer, test_dataset, test_df, id2label):
    """Evaluate model on test set"""
    print("\n" + "="*70)
    print("MODEL EVALUATION")
    print("="*70)
    
    print(" Evaluating on test set...")
    predictions = trainer.predict(test_dataset)
    
    y_true = predictions.label_ids
    y_pred = predictions.predictions.argmax(-1)
    
    # Calculate metrics
    acc = accuracy_score(y_true, y_pred)
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average='weighted', zero_division=0
    )
    
    print(f"\n Test Set Performance:")
    print(f"  Accuracy : {acc:.4f}")
    print(f"  Precision: {precision:.4f}")
    print(f"  Recall   : {recall:.4f}")
    print(f"  F1-Score : {f1:.4f}")
    
    # Classification report
    print(f"\n Classification Report:")
    y_true_labels = [id2label[i] for i in y_true]
    y_pred_labels = [id2label[i] for i in y_pred]
    print(classification_report(y_true_labels, y_pred_labels, zero_division=0))
    
    # Save detailed results
    results_df = test_df.copy()
    results_df['predicted_label'] = y_pred
    results_df['predicted_category'] = results_df['predicted_label'].map(id2label)
    results_df['correct'] = results_df['category'] == results_df['predicted_category']
    
    results_path = 'reports/transformer_predictions.csv'
    results_df.to_csv(results_path, index=False)
    print(f"\n Predictions saved: {results_path}")
    
    metrics = {
        'test_accuracy': float(acc),
        'test_precision': float(precision),
        'test_recall': float(recall),
        'test_f1_score': float(f1)
    }
    
    return metrics


def save_model(trainer, tokenizer, metrics, id2label, label2id):
    """Save trained model and metadata"""
    print("\n" + "="*70)
    print("SAVING MODEL")
    print("="*70)
    
    # Save model and tokenizer
    model_dir = 'models/transformer/final_model'
    trainer.save_model(model_dir)
    tokenizer.save_pretrained(model_dir)
    
    print(f" Model saved: {model_dir}")
    
    # Save metadata
    metadata = {
        'model_name': MODEL_NAME,
        'model_type': 'Transformer (MiniLM)',
        'test_metrics': metrics,
        'training_config': {
            'max_length': MAX_LENGTH,
            'batch_size': BATCH_SIZE,
            'num_epochs': NUM_EPOCHS,
            'learning_rate': LEARNING_RATE
        },
        'label2id': label2id,
        'id2label': id2label,
        'num_labels': len(id2label),
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'random_state': RANDOM_STATE
    }
    
    metadata_path = 'models/transformer/model_metadata.json'
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2)
    
    print(f" Metadata saved: {metadata_path}")
    
    # Create model info report
    report_lines = []
    report_lines.append("="*70)
    report_lines.append("TRANSFORMER EXPENSE CLASSIFIER - MODEL INFO")
    report_lines.append("="*70)
    report_lines.append(f"Training Date: {metadata['timestamp']}")
    report_lines.append(f"Base Model: {MODEL_NAME}")
    report_lines.append(f"Model Type: Transformer (MiniLM)")
    report_lines.append("")
    report_lines.append("Test Performance:")
    report_lines.append(f"  Accuracy : {metrics['test_accuracy']:.4f}")
    report_lines.append(f"  Precision: {metrics['test_precision']:.4f}")
    report_lines.append(f"  Recall   : {metrics['test_recall']:.4f}")
    report_lines.append(f"  F1-Score : {metrics['test_f1_score']:.4f}")
    report_lines.append("")
    report_lines.append("Training Configuration:")
    report_lines.append(f"  Epochs: {NUM_EPOCHS}")
    report_lines.append(f"  Batch Size: {BATCH_SIZE}")
    report_lines.append(f"  Learning Rate: {LEARNING_RATE}")
    report_lines.append(f"  Max Length: {MAX_LENGTH}")
    report_lines.append("")
    report_lines.append(f"Categories: {len(id2label)}")
    for idx, label in id2label.items():
        report_lines.append(f"  {idx}: {label}")
    report_lines.append("="*70)
    
    report_path = 'reports/transformer_model_info.txt'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f" Report saved: {report_path}")


def test_predictions(model_dir, tokenizer):
    """Test model with example predictions"""
    print("\n" + "="*70)
    print("TESTING PREDICTIONS")
    print("="*70)
    
    # Load model for inference
    classifier = pipeline(
        'text-classification',
        model=model_dir,
        tokenizer=tokenizer,
        device=-1  # CPU
    )
    
    test_examples = [
        "Starbucks Coffee",
        "Uber ride downtown",
        "Amazon purchase",
        "CVS Pharmacy prescription",
        "Electric bill payment",
        "Netflix subscription",
        "Salary deposit"
    ]
    
    print("\n Sample Predictions:")
    for text in test_examples:
        result = classifier(text)[0]
        print(f"\n  Text: {text}")
        print(f"  Category: {result['label']}")
        print(f"  Confidence: {result['score']:.2%}")


def main():
    """Main pipeline execution"""
    print("\n" + "="*70)
    print("TRANSFORMER EXPENSE CLASSIFIER TRAINING")
    print("="*70)
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    overall_start = time.time()
    
    # 1. Load data (use sample for faster training)
    df = load_dataset(sample_size=10000)  # Use 10K for demo, remove for full dataset
    
    # 2. Prepare data
    df, label2id, id2label = prepare_data(df)
    
    # 3. Split data
    train_df, val_df, test_df = split_data(df)
    
    # 4. Load tokenizer and model
    print("\n" + "="*70)
    print("LOADING PRE-TRAINED MODEL")
    print("="*70)
    
    print(f" Loading tokenizer: {MODEL_NAME}")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    
    print(f" Loading model: {MODEL_NAME}")
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
        num_labels=len(label2id),
        id2label=id2label,
        label2id=label2id
    )
    
    print(" Model and tokenizer loaded!")
    
    # 5. Tokenize data
    train_encodings, val_encodings, test_encodings = tokenize_data(
        train_df, val_df, test_df, tokenizer
    )
    
    # 6. Create datasets
    print("\n Creating PyTorch datasets...")
    train_dataset = TransactionDataset(train_encodings, train_df['label'].values)
    val_dataset = TransactionDataset(val_encodings, val_df['label'].values)
    test_dataset = TransactionDataset(test_encodings, test_df['label'].values)
    
    # 7. Train model
    trainer = train_model(train_dataset, val_dataset, model, id2label)
    
    # 8. Evaluate model
    metrics = evaluate_model(trainer, test_dataset, test_df, id2label)
    
    # 9. Save model
    save_model(trainer, tokenizer, metrics, id2label, label2id)
    
    # 10. Test predictions
    test_predictions('models/transformer/final_model', tokenizer)
    
    # Summary
    total_time = time.time() - overall_start
    
    print("\n" + "="*70)
    print("TRAINING COMPLETE!")
    print("="*70)
    print(f" Model: {MODEL_NAME}")
    print(f" Test Accuracy: {metrics['test_accuracy']:.4f}")
    print(f" Test F1-Score: {metrics['test_f1_score']:.4f}")
    print(f" Total Time: {total_time:.2f}s ({total_time/60:.1f} minutes)")
    print(f" Model saved: models/transformer/final_model/")
    print(f" Reports saved: reports/")
    print("="*70)
    print("\n Bonus Feature Complete: Transformer Model Trained!")
    print("="*70)


if __name__ == "__main__":
    main()
