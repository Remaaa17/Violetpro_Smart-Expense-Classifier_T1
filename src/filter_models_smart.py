"""
Smart Model Filter - Based on Accuracy, Training Time, and Prediction Speed
============================================================================
This script filters models based on multiple criteria:
1. Accuracy >= 90%
2. Training time (faster models preferred)
3. Prediction speed (response time for test cases)

Usage:
    python filter_models_smart.py
"""

import os
import shutil
import pandas as pd
import numpy as np
from pathlib import Path
import joblib
import time

# Configuration
ACCURACY_THRESHOLD = 0.90  # 90% minimum accuracy
MODELS_DIR = Path("models")
BACKUP_DIR = Path("models/backup_filtered")
RESULTS_CSV = Path("reports/full_dataset_model_comparison.csv")

def format_time(seconds):
    """Format seconds into human-readable time"""
    if seconds < 60:
        return f"{seconds:.2f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.2f}m ({seconds:.0f}s)"
    else:
        hours = seconds / 3600
        return f"{hours:.2f}h ({seconds:.0f}s)"

def calculate_score(row, max_efficiency):
    """
    Calculate overall model score based on:
    - Accuracy (70% weight)
    - Training time (15% weight - faster is better)
    - Prediction efficiency (15% weight)
    """
    accuracy_score = row['Accuracy'] * 0.70
    
    # Normalize training time (inverse - lower is better)
    # Use log scale to handle very different training times
    training_score = 0.15 * (1 / (1 + np.log10(row['Training Time (s)'] + 1)))
    
    # Prediction efficiency score (accuracy per second)
    pred_efficiency = row['Accuracy'] / (row['Training Time (s)'] + 1)
    efficiency_score = 0.15 * (pred_efficiency / max_efficiency)
    
    return accuracy_score + training_score + efficiency_score

def test_prediction_speed(model_path, vectorizer_path, sample_size=1000):
    """Test model prediction speed on sample data"""
    try:
        model = joblib.load(model_path)
        vectorizer = joblib.load(vectorizer_path)
        
        # Create sample test data
        sample_texts = ["Payment to store #123"] * sample_size
        X_sample = vectorizer.transform(sample_texts)
        
        # Time predictions
        start = time.time()
        predictions = model.predict(X_sample)
        end = time.time()
        
        prediction_time = end - start
        avg_time_per_prediction = (prediction_time / sample_size) * 1000  # in milliseconds
        
        return prediction_time, avg_time_per_prediction
    except Exception as e:
        print(f"    Error testing prediction speed: {e}")
        return None, None

def main():
    print("=" * 120)
    print("SMART MODEL FILTER - Accuracy + Training Time + Prediction Speed")
    print("=" * 120)
    print(f"\nMinimum accuracy threshold: {ACCURACY_THRESHOLD * 100:.0f}%")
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
    
    # Filter by minimum accuracy
    print(f"\n{'=' * 120}")
    print(f"STEP 1: FILTER BY ACCURACY (>={ACCURACY_THRESHOLD * 100:.0f}%)")
    print(f"{'=' * 120}")
    
    high_accuracy_models = results_df[results_df['Accuracy'] >= ACCURACY_THRESHOLD].copy()
    low_accuracy_models = results_df[results_df['Accuracy'] < ACCURACY_THRESHOLD].copy()
    
    print(f"\nModels passing accuracy threshold: {len(high_accuracy_models)}")
    print(f"Models below accuracy threshold: {len(low_accuracy_models)}")
    
    if len(low_accuracy_models) > 0:
        print("\nModels excluded (low accuracy):")
        for idx, row in low_accuracy_models.iterrows():
            print(f"  {row['Model']:30s} - Accuracy: {row['Accuracy']*100:.2f}%")
    
    # Analyze high-accuracy models
    if len(high_accuracy_models) == 0:
        print("\nNo models meet the accuracy threshold!")
        return
    
    print(f"\n{'=' * 120}")
    print(f"STEP 2: ANALYZE TRAINING TIME & EFFICIENCY")
    print(f"{'=' * 120}")
    
    # Display training time analysis
    print("\nHigh-accuracy models ranked by training time:")
    print(f"{'Model':<30} {'Accuracy':<12} {'Training Time':<20} {'Acc/Time Ratio':<15}")
    print("-" * 120)
    
    for idx, row in high_accuracy_models.sort_values('Training Time (s)').iterrows():
        acc_per_sec = row['Accuracy'] / row['Training Time (s)']
        print(f"{row['Model']:<30} {row['Accuracy']*100:>6.2f}%      "
              f"{format_time(row['Training Time (s)']):<20} {acc_per_sec:.6f}")
    
    # Test prediction speeds for existing models
    print(f"\n{'=' * 120}")
    print(f"STEP 3: TEST PREDICTION SPEED (1000 samples)")
    print(f"{'=' * 120}")
    
    vectorizer_path = MODELS_DIR / "full_dataset_tfidf_vectorizer.joblib"
    
    if not vectorizer_path.exists():
        print(f"\nWARNING: Vectorizer not found at {vectorizer_path}")
        print("Skipping prediction speed tests.")
        prediction_speeds = {}
    else:
        print(f"\nTesting prediction speed for existing models...")
        print(f"{'Model':<30} {'Total Time':<15} {'Avg per Prediction':<20} {'Throughput':<15}")
        print("-" * 120)
        
        prediction_speeds = {}
        
        for idx, row in high_accuracy_models.iterrows():
            model_name = row['Model']
            safe_name = model_name.lower().replace(' ', '_')
            model_path = MODELS_DIR / f"full_dataset_{safe_name}.joblib"
            
            if model_path.exists():
                total_time, avg_time = test_prediction_speed(model_path, vectorizer_path)
                if total_time is not None:
                    throughput = 1000 / total_time  # predictions per second
                    prediction_speeds[model_name] = {
                        'total_time': total_time,
                        'avg_time_ms': avg_time,
                        'throughput': throughput
                    }
                    print(f"{model_name:<30} {format_time(total_time):<15} "
                          f"{avg_time:.4f} ms           {throughput:.0f} pred/sec")
            else:
                print(f"{model_name:<30} {'Model file not found':<15}")
    
    # Calculate overall scores
    print(f"\n{'=' * 120}")
    print(f"STEP 4: CALCULATE OVERALL SCORES")
    print(f"{'=' * 120}")
    print("\nScore components:")
    print("  - Accuracy: 70% weight")
    print("  - Training speed: 15% weight")
    print("  - Prediction efficiency: 15% weight")
    
    # Calculate max efficiency for normalization
    max_efficiency = (high_accuracy_models['Accuracy'] / (high_accuracy_models['Training Time (s)'] + 1)).max()
    
    high_accuracy_models['Score'] = high_accuracy_models.apply(lambda row: calculate_score(row, max_efficiency), axis=1)
    high_accuracy_models = high_accuracy_models.sort_values('Score', ascending=False)
    
    print(f"\n{'Model':<30} {'Accuracy':<12} {'Training Time':<20} {'Score':<10} {'Rank':<6}")
    print("-" * 120)
    
    for rank, (idx, row) in enumerate(high_accuracy_models.iterrows(), 1):
        print(f"{row['Model']:<30} {row['Accuracy']*100:>6.2f}%      "
              f"{format_time(row['Training Time (s)']):<20} {row['Score']:.4f}    #{rank}")
    
    # Recommendations
    print(f"\n{'=' * 120}")
    print(f"RECOMMENDATIONS")
    print(f"{'=' * 120}")
    
    best_model = high_accuracy_models.iloc[0]
    fastest_training = high_accuracy_models.sort_values('Training Time (s)').iloc[0]
    
    print(f"\nBest Overall Model: {best_model['Model']}")
    print(f"  - Accuracy: {best_model['Accuracy']*100:.2f}%")
    print(f"  - Training Time: {format_time(best_model['Training Time (s)'])}")
    print(f"  - Overall Score: {best_model['Score']:.4f}")
    
    print(f"\nFastest Training: {fastest_training['Model']}")
    print(f"  - Accuracy: {fastest_training['Accuracy']*100:.2f}%")
    print(f"  - Training Time: {format_time(fastest_training['Training Time (s)'])}")
    
    if prediction_speeds:
        fastest_pred_model = max(prediction_speeds, key=lambda x: prediction_speeds[x]['throughput'])
        print(f"\nFastest Prediction: {fastest_pred_model}")
        print(f"  - Throughput: {prediction_speeds[fastest_pred_model]['throughput']:.0f} predictions/sec")
        print(f"  - Avg time per prediction: {prediction_speeds[fastest_pred_model]['avg_time_ms']:.4f} ms")
    
    # Top 3 recommendations for different use cases
    print(f"\n{'=' * 120}")
    print(f"TOP MODELS FOR DIFFERENT USE CASES")
    print(f"{'=' * 120}")
    
    print("\nFor Production (Best Balance):")
    for i, (idx, row) in enumerate(high_accuracy_models.head(3).iterrows(), 1):
        pred_info = ""
        if row['Model'] in prediction_speeds:
            pred_info = f" | {prediction_speeds[row['Model']]['throughput']:.0f} pred/sec"
        print(f"  {i}. {row['Model']} - {row['Accuracy']*100:.2f}% | "
              f"{format_time(row['Training Time (s)'])}{pred_info}")
    
    print("\nFor Real-Time Applications (Fastest Prediction):")
    if prediction_speeds:
        sorted_by_speed = sorted(prediction_speeds.items(), 
                                key=lambda x: x[1]['throughput'], reverse=True)
        for i, (model_name, speed_info) in enumerate(sorted_by_speed[:3], 1):
            model_row = high_accuracy_models[high_accuracy_models['Model'] == model_name].iloc[0]
            print(f"  {i}. {model_name} - {model_row['Accuracy']*100:.2f}% | "
                  f"{speed_info['throughput']:.0f} pred/sec | "
                  f"{speed_info['avg_time_ms']:.4f} ms per prediction")
    
    print("\nFor Development/Testing (Fastest Training):")
    fastest_models = high_accuracy_models.sort_values('Training Time (s)').head(3)
    for i, (idx, row) in enumerate(fastest_models.iterrows(), 1):
        print(f"  {i}. {row['Model']} - {row['Accuracy']*100:.2f}% | "
              f"{format_time(row['Training Time (s)'])} training time")
    
    # Ask which models to keep
    print(f"\n{'=' * 120}")
    print(f"MODEL SELECTION")
    print(f"{'=' * 120}")
    
    print("\nOptions:")
    print("  1. Keep top 3 models (best balance)")
    print("  2. Keep top 5 models")
    print("  3. Keep all high-accuracy models (>=90%)")
    print("  4. Custom selection")
    print("  5. Cancel (no changes)")
    
    choice = input("\nSelect option (1-5): ").strip()
    
    models_to_keep = []
    
    if choice == '1':
        models_to_keep = high_accuracy_models.head(3)['Model'].tolist()
    elif choice == '2':
        models_to_keep = high_accuracy_models.head(5)['Model'].tolist()
    elif choice == '3':
        models_to_keep = high_accuracy_models['Model'].tolist()
    elif choice == '4':
        print("\nEnter model names to keep (comma-separated):")
        for idx, row in high_accuracy_models.iterrows():
            print(f"  - {row['Model']}")
        custom = input("\nModels to keep: ").strip()
        models_to_keep = [m.strip() for m in custom.split(',')]
    else:
        print("\nOperation cancelled.")
        return
    
    # Determine models to remove
    models_to_remove = []
    for idx, row in high_accuracy_models.iterrows():
        if row['Model'] not in models_to_keep:
            models_to_remove.append(row['Model'])
    
    # Add low accuracy models to removal list
    for idx, row in low_accuracy_models.iterrows():
        models_to_remove.append(row['Model'])
    
    print(f"\n{'=' * 120}")
    print(f"SUMMARY")
    print(f"{'=' * 120}")
    print(f"\nModels to keep: {len(models_to_keep)}")
    for model in models_to_keep:
        row = high_accuracy_models[high_accuracy_models['Model'] == model].iloc[0]
        print(f"  - {model} ({row['Accuracy']*100:.2f}%)")
    
    print(f"\nModels to move to backup: {len(models_to_remove)}")
    for model in models_to_remove:
        if model in high_accuracy_models['Model'].values:
            row = high_accuracy_models[high_accuracy_models['Model'] == model].iloc[0]
            print(f"  - {model} ({row['Accuracy']*100:.2f}%)")
        else:
            row = low_accuracy_models[low_accuracy_models['Model'] == model].iloc[0]
            print(f"  - {model} ({row['Accuracy']*100:.2f}% - low accuracy)")
    
    # Move models to backup
    if len(models_to_remove) > 0:
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        print(f"\nMoving models to backup folder: {BACKUP_DIR}")
        
        moved_count = 0
        not_found_count = 0
        
        for model_name in models_to_remove:
            safe_name = model_name.lower().replace(' ', '_')
            model_file = MODELS_DIR / f"full_dataset_{safe_name}.joblib"
            
            if model_file.exists():
                backup_file = BACKUP_DIR / model_file.name
                shutil.move(str(model_file), str(backup_file))
                print(f"  Moved: {model_file.name}")
                moved_count += 1
            else:
                not_found_count += 1
        
        print(f"\nModels moved: {moved_count}")
        print(f"Models not found: {not_found_count}")
    
    print(f"\n{'=' * 120}")
    print(f"OPERATION COMPLETED")
    print(f"{'=' * 120}")
    print(f"\nYou now have {len(models_to_keep)} optimized models")
    print(f"Backup location: {BACKUP_DIR.absolute()}")

if __name__ == "__main__":
    main()
