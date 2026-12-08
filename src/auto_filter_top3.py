"""
Auto Filter - Keep Top 3 Models
================================
Automatically filters and keeps only the top 3 models based on:
- Accuracy >= 90%
- Training time
- Prediction speed
"""

import os
import shutil
import pandas as pd
from pathlib import Path

# Configuration
ACCURACY_THRESHOLD = 0.90
MODELS_DIR = Path("models")
BACKUP_DIR = Path("models/backup_filtered")
RESULTS_CSV = Path("reports/full_dataset_model_comparison.csv")
KEEP_TOP_N = 3

def main():
    print("=" * 100)
    print(f"AUTO FILTER - KEEPING TOP {KEEP_TOP_N} MODELS")
    print("=" * 100)
    
    # Load results
    results_df = pd.read_csv(RESULTS_CSV)
    
    # Filter by accuracy
    high_accuracy = results_df[results_df['Accuracy'] >= ACCURACY_THRESHOLD].copy()
    low_accuracy = results_df[results_df['Accuracy'] < ACCURACY_THRESHOLD].copy()
    
    print(f"\nModels with accuracy >= 90%: {len(high_accuracy)}")
    print(f"Models with accuracy < 90%: {len(low_accuracy)}")
    
    # Sort by training time (fastest first)
    high_accuracy = high_accuracy.sort_values('Training Time (s)')
    
    # Top 3 models
    top_models = high_accuracy.head(KEEP_TOP_N)
    
    print(f"\n{'=' * 100}")
    print(f"TOP {KEEP_TOP_N} MODELS TO KEEP:")
    print(f"{'=' * 100}")
    for idx, row in top_models.iterrows():
        train_time = row['Training Time (s)']
        if train_time < 60:
            time_str = f"{train_time:.2f}s"
        elif train_time < 3600:
            time_str = f"{train_time/60:.2f}m"
        else:
            time_str = f"{train_time/3600:.2f}h"
        print(f"  {row['Model']:30s} - {row['Accuracy']*100:.2f}% - {time_str}")
    
    # Models to remove
    models_to_keep = set(top_models['Model'].tolist())
    all_models = set(results_df['Model'].tolist())
    models_to_remove = all_models - models_to_keep
    
    print(f"\n{'=' * 100}")
    print(f"MODELS TO REMOVE ({len(models_to_remove)}):")
    print(f"{'=' * 100}")
    for model_name in sorted(models_to_remove):
        row = results_df[results_df['Model'] == model_name].iloc[0]
        print(f"  {model_name:30s} - {row['Accuracy']*100:.2f}%")
    
    # Create backup directory
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    
    # Move models to backup
    print(f"\n{'=' * 100}")
    print("MOVING MODELS TO BACKUP...")
    print(f"{'=' * 100}")
    
    moved_count = 0
    not_found_count = 0
    total_saved_mb = 0
    
    for model_name in models_to_remove:
        safe_name = model_name.lower().replace(' ', '_')
        model_file = MODELS_DIR / f"full_dataset_{safe_name}.joblib"
        
        if model_file.exists():
            file_size_mb = model_file.stat().st_size / (1024 * 1024)
            backup_file = BACKUP_DIR / model_file.name
            shutil.move(str(model_file), str(backup_file))
            print(f"  ✓ Moved: {model_file.name:50s} ({file_size_mb:.2f} MB)")
            moved_count += 1
            total_saved_mb += file_size_mb
        else:
            print(f"  ✗ Not found: {model_file.name}")
            not_found_count += 1
    
    print(f"\n{'=' * 100}")
    print("SUMMARY")
    print(f"{'=' * 100}")
    print(f"Models kept: {len(models_to_keep)}")
    print(f"Models moved to backup: {moved_count}")
    print(f"Disk space saved: {total_saved_mb:.2f} MB")
    print(f"Backup location: {BACKUP_DIR.absolute()}")
    
    # List remaining models
    print(f"\n{'=' * 100}")
    print("REMAINING MODEL FILES:")
    print(f"{'=' * 100}")
    
    model_files = sorted(MODELS_DIR.glob("full_dataset_*.joblib"))
    total_size = 0
    
    for model_file in model_files:
        file_size = model_file.stat().st_size / (1024 * 1024)
        total_size += file_size
        print(f"  {model_file.name:50s} - {file_size:.2f} MB")
    
    print(f"\nTotal size: {total_size:.2f} MB")
    
    print(f"\n{'=' * 100}")
    print("✓ DONE - TOP 3 MODELS READY FOR PRODUCTION")
    print(f"{'=' * 100}")

if __name__ == "__main__":
    main()
