"""
Filter Saved Models by Accuracy (Automatic)
============================================
This script automatically filters models and keeps only those with >90% accuracy.
Models below 90% are moved to a backup folder without confirmation.

Usage:
    python filter_models_auto.py
"""

import os
import shutil
import pandas as pd
from pathlib import Path

# Configuration
ACCURACY_THRESHOLD = 0.90  # 90%
MODELS_DIR = Path("models")
BACKUP_DIR = Path("models/backup_below_90_percent")
RESULTS_CSV = Path("reports/full_dataset_model_comparison.csv")

def main():
    print("=" * 100)
    print("FILTERING SAVED MODELS BY ACCURACY (AUTOMATIC)")
    print("=" * 100)
    print(f"\nAccuracy threshold: {ACCURACY_THRESHOLD * 100:.0f}%")
    print(f"Models directory: {MODELS_DIR}")
    print(f"Results file: {RESULTS_CSV}")
    
    # Check if results file exists
    if not RESULTS_CSV.exists():
        print(f"\nERROR: Results file not found: {RESULTS_CSV}")
        print("Please run the notebook first to generate results.")
        return
    
    # Load results
    print(f"\nLoading results from {RESULTS_CSV}...")
    results_df = pd.read_csv(RESULTS_CSV)
    print(f"Total models in results: {len(results_df)}")
    
    # Filter models by accuracy
    models_to_keep = results_df[results_df['Accuracy'] >= ACCURACY_THRESHOLD]
    models_to_remove = results_df[results_df['Accuracy'] < ACCURACY_THRESHOLD]
    
    print(f"\nModels with accuracy >= {ACCURACY_THRESHOLD * 100:.0f}%: {len(models_to_keep)}")
    print(f"Models with accuracy < {ACCURACY_THRESHOLD * 100:.0f}%: {len(models_to_remove)}")
    
    # Display models to keep
    print(f"\n{'=' * 100}")
    print("MODELS TO KEEP (>=90% accuracy):")
    print(f"{'=' * 100}")
    if len(models_to_keep) > 0:
        for idx, row in models_to_keep.iterrows():
            print(f"  {row['Model']:30s} - Accuracy: {row['Accuracy']*100:.4f}% - F1: {row['F1-Score']*100:.4f}%")
    else:
        print("  None")
    
    # Display models to remove
    print(f"\n{'=' * 100}")
    print("MODELS TO REMOVE (<90% accuracy):")
    print(f"{'=' * 100}")
    if len(models_to_remove) > 0:
        for idx, row in models_to_remove.iterrows():
            print(f"  {row['Model']:30s} - Accuracy: {row['Accuracy']*100:.4f}% - F1: {row['F1-Score']*100:.4f}%")
    else:
        print("  None")
    
    # Process removal
    if len(models_to_remove) > 0:
        # Create backup directory
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        print(f"\nCreated backup directory: {BACKUP_DIR}")
        
        # Move low-accuracy models to backup
        moved_count = 0
        not_found_count = 0
        
        print("\nMoving models to backup...")
        for idx, row in models_to_remove.iterrows():
            model_name = row['Model']
            safe_name = model_name.lower().replace(' ', '_')
            model_file = MODELS_DIR / f"full_dataset_{safe_name}.joblib"
            
            if model_file.exists():
                backup_file = BACKUP_DIR / model_file.name
                shutil.move(str(model_file), str(backup_file))
                print(f"  Moved: {model_file.name}")
                moved_count += 1
            else:
                print(f"  Not found: {model_file.name}")
                not_found_count += 1
        
        print(f"\n{'=' * 100}")
        print("SUMMARY")
        print(f"{'=' * 100}")
        print(f"Models moved to backup: {moved_count}")
        print(f"Models not found: {not_found_count}")
        print(f"Models remaining in {MODELS_DIR}: {len(models_to_keep)}")
        print(f"\nBackup location: {BACKUP_DIR.absolute()}")
        
        # List remaining model files
        print(f"\n{'=' * 100}")
        print(f"REMAINING MODEL FILES IN {MODELS_DIR}:")
        print(f"{'=' * 100}")
        model_files = sorted(MODELS_DIR.glob("full_dataset_*.joblib"))
        
        total_model_size = 0
        for model_file in model_files:
            file_size = model_file.stat().st_size / (1024 * 1024)  # Convert to MB
            total_model_size += file_size
            print(f"  {model_file.name:50s} - {file_size:.2f} MB")
        
        # Also list vectorizer and encoder
        vectorizer_file = MODELS_DIR / "full_dataset_tfidf_vectorizer.joblib"
        encoder_file = MODELS_DIR / "full_dataset_label_encoder.joblib"
        
        if vectorizer_file.exists():
            file_size = vectorizer_file.stat().st_size / (1024 * 1024)
            print(f"  {vectorizer_file.name:50s} - {file_size:.2f} MB")
        
        if encoder_file.exists():
            file_size = encoder_file.stat().st_size / (1024 * 1024)
            print(f"  {encoder_file.name:50s} - {file_size:.2f} MB")
        
        total_size = sum(f.stat().st_size for f in MODELS_DIR.glob("*.joblib")) / (1024 * 1024)
        print(f"\nTotal size of remaining files: {total_size:.2f} MB")
        print(f"Space saved: {(moved_count * (total_model_size / len(model_files))):.2f} MB (approximate)")
        
    else:
        print("\nNo models to remove. All models meet the accuracy threshold.")
    
    print(f"\n{'=' * 100}")
    print("OPERATION COMPLETED SUCCESSFULLY")
    print(f"{'=' * 100}")
    print(f"\nYou now have {len(models_to_keep)} high-quality models (>90% accuracy)")
    print("All removed models are safely backed up in: models/backup_below_90_percent/")

if __name__ == "__main__":
    main()
