"""
Complete Model Analysis - All Models in models/ Directory
Includes root models and subdirectories
"""

import os
import pickle
import time
import numpy as np
import pandas as pd
from pathlib import Path
import joblib

print("="*100)
print("COMPLETE MODEL ANALYSIS - ALL MODELS IN models/ DIRECTORY")
print("="*100)
print()

# Test data for different languages
test_data = {
    'Pure English': [
        "paid for uber ride to airport",
        "bought groceries at Carrefour supermarket",
        "paid electricity bill for this month",
        "restaurant lunch with colleagues",
        "monthly netflix subscription payment"
    ],
    'Pure Arabic': [
        "دفعت فاتورة الكهرباء لهذا الشهر",
        "اشتريت بقالة من كارفور",
        "دفعت اشتراك نتفليكس الشهري",
        "وجبة غداء في مطعم ماكدونالدز",
        "رحلة أوبر إلى المطار"
    ],
    'Code-Switched': [
        "دفعت في McDonald's حوالي 150 جنيه",
        "اشتريت groceries من Carrefour",
        "paid for uber ride من البيت للمطار",
        "monthly Netflix subscription دفعت اليوم",
        "electricity bill حوالي 200 جنيه"
    ]
}

# Find all model directories
base_path = 'models'
model_locations = []

# Root directory models
root_models = {}
root_files = os.listdir(base_path)
for f in root_files:
    if f.endswith('.pkl') and f not in ['test_data.pkl', 'train_data_smote.pkl', 'train_data_smotetomek.pkl']:
        if 'tfidf_vectorizer' in f:
            root_models['tfidf'] = os.path.join(base_path, f)
        elif 'label_encoder' in f:
            root_models['encoder'] = os.path.join(base_path, f)

if root_models:
    model_locations.append({
        'name': 'Root Directory (Balanced Models)',
        'path': base_path,
        'models': root_models
    })

# Subdirectory models
for subdir in os.listdir(base_path):
    subdir_path = os.path.join(base_path, subdir)
    if os.path.isdir(subdir_path):
        model_locations.append({
            'name': subdir.replace('_', ' ').title(),
            'path': subdir_path,
            'models': {}
        })

all_results = []

# Analyze each location
for location in model_locations:
    print(f"\n{'='*100}")
    print(f"LOCATION: {location['name']}")
    print(f"Path: {location['path']}")
    print(f"{'='*100}\n")
    
    # Find model files
    files = os.listdir(location['path'])
    model_files = [f for f in files if f.endswith('.pkl') and f not in ['tfidf_vectorizer.pkl', 'label_encoder.pkl', 'test_data.pkl', 'train_data_smote.pkl', 'train_data_smotetomek.pkl']]
    
    if not model_files:
        print("No model files found.\n")
        continue
    
    print(f"Models found: {len(model_files)}")
    print(f"Files: {', '.join(model_files)}\n")
    
    # Try to load vectorizer and encoder
    vectorizer = None
    label_encoder = None
    
    try:
        vec_path = os.path.join(location['path'], 'tfidf_vectorizer.pkl')
        enc_path = os.path.join(location['path'], 'label_encoder.pkl')
        
        if os.path.exists(vec_path):
            try:
                vectorizer = joblib.load(vec_path)
            except:
                with open(vec_path, 'rb') as f:
                    vectorizer = pickle.load(f)
            print(f"[OK] Loaded TF-IDF vectorizer")
        
        if os.path.exists(enc_path):
            try:
                label_encoder = joblib.load(enc_path)
            except:
                with open(enc_path, 'rb') as f:
                    label_encoder = pickle.load(f)
            print(f"[OK] Loaded label encoder")
            
        if vectorizer and label_encoder:
            print(f"  Features: {len(vectorizer.get_feature_names_out())}")
            print(f"  Categories: {len(label_encoder.classes_)}")
            print(f"  Classes: {', '.join(label_encoder.classes_)}\n")
    except Exception as e:
        print(f"[WARNING] Could not load vectorizer/encoder: {e}\n")
    
    # Analyze each model
    for model_file in sorted(model_files):
        model_path = os.path.join(location['path'], model_file)
        model_name = model_file.replace('.pkl', '').replace('_', ' ').title()
        
        print(f"\n{'-'*100}")
        print(f"MODEL: {model_name}")
        print(f"{'-'*100}")
        
        # Get file size
        file_size_bytes = os.path.getsize(model_path)
        file_size_kb = file_size_bytes / 1024
        file_size_mb = file_size_kb / 1024
        
        print(f"File Size: {file_size_kb:.2f} KB ({file_size_mb:.2f} MB)")
        
        # Load model
        try:
            try:
                model = joblib.load(model_path)
            except:
                with open(model_path, 'rb') as f:
                    model = pickle.load(f)
            print(f"[OK] Model loaded successfully")
        except Exception as e:
            print(f"[ERROR] Failed to load model: {e}")
            
            # Store basic info even if can't load
            all_results.append({
                'Location': location['name'],
                'Model': model_name,
                'Size_KB': file_size_kb,
                'Size_MB': file_size_mb,
                'Status': 'Load Failed',
                'Error': str(e)
            })
            continue
        
        # Test on different languages if vectorizer available
        if vectorizer and label_encoder:
            language_results = {}
            
            for lang_type, samples in test_data.items():
                print(f"\n  Testing on {lang_type}:")
                
                response_times = []
                predictions = []
                confidences = []
                
                for sample in samples:
                    try:
                        X = vectorizer.transform([sample])
                        
                        start = time.time()
                        pred = model.predict(X)[0]
                        end = time.time()
                        
                        response_time_ms = (end - start) * 1000
                        response_times.append(response_time_ms)
                        
                        # Get confidence
                        if hasattr(model, 'predict_proba'):
                            proba = model.predict_proba(X)[0]
                            confidence = proba.max() * 100
                        elif hasattr(model, 'decision_function'):
                            decision = model.decision_function(X)[0]
                            if isinstance(decision, np.ndarray):
                                confidence = (decision.max() / 10) * 100
                            else:
                                confidence = 75.0
                        else:
                            confidence = 70.0
                        
                        confidences.append(confidence)
                        predictions.append(pred)
                        
                    except Exception as e:
                        print(f"    [ERROR] {e}")
                        continue
                
                if response_times:
                    avg_time = np.mean(response_times)
                    min_time = np.min(response_times)
                    max_time = np.max(response_times)
                    avg_confidence = np.mean(confidences)
                    
                    print(f"    Response Time: {avg_time:.2f} ms (min: {min_time:.2f}, max: {max_time:.2f})")
                    print(f"    Avg Confidence: {avg_confidence:.1f}%")
                    print(f"    Predictions: {len(set(predictions))} unique categories")
                    
                    language_results[lang_type] = {
                        'avg_time_ms': avg_time,
                        'min_time_ms': min_time,
                        'max_time_ms': max_time,
                        'avg_confidence': avg_confidence,
                        'samples_tested': len(samples)
                    }
            
            # Overall stats
            if language_results:
                all_times = [v['avg_time_ms'] for v in language_results.values()]
                all_confidences = [v['avg_confidence'] for v in language_results.values()]
                
                overall_avg_time = np.mean(all_times)
                overall_avg_confidence = np.mean(all_confidences)
                
                print(f"\n  OVERALL PERFORMANCE:")
                print(f"    Average Response Time: {overall_avg_time:.2f} ms")
                print(f"    Average Confidence: {overall_avg_confidence:.1f}%")
                
                # Deployment analysis
                print(f"\n  DEPLOYMENT ANALYSIS:")
                
                if file_size_kb < 100:
                    size_rating = "Excellent (< 100 KB)"
                    deployment_tier = "Edge/Mobile/Serverless"
                elif file_size_kb < 500:
                    size_rating = "Very Good (< 500 KB)"
                    deployment_tier = "Serverless/Cloud"
                elif file_size_mb < 5:
                    size_rating = "Good (< 5 MB)"
                    deployment_tier = "Cloud/Server"
                else:
                    size_rating = "Large (> 5 MB)"
                    deployment_tier = "Server only"
                
                print(f"    Size Rating: {size_rating}")
                print(f"    Best Deployment: {deployment_tier}")
                
                if overall_avg_time < 5:
                    speed_rating = "Excellent (< 5 ms)"
                elif overall_avg_time < 10:
                    speed_rating = "Very Good (< 10 ms)"
                elif overall_avg_time < 50:
                    speed_rating = "Good (< 50 ms)"
                else:
                    speed_rating = "Acceptable (> 50 ms)"
                
                print(f"    Speed Rating: {speed_rating}")
                
                # Deployment score
                size_score = 100 if file_size_kb < 100 else (500 / file_size_kb * 100 if file_size_kb < 500 else 50)
                speed_score = 100 if overall_avg_time < 5 else (20 / overall_avg_time * 100 if overall_avg_time < 20 else 50)
                confidence_score = overall_avg_confidence
                
                deployment_score = (size_score * 0.3 + speed_score * 0.3 + confidence_score * 0.4)
                
                print(f"    Deployment Score: {deployment_score:.1f}/100")
                
                if deployment_score >= 85:
                    recommendation = "[5-STAR] HIGHLY RECOMMENDED"
                elif deployment_score >= 75:
                    recommendation = "[4-STAR] RECOMMENDED"
                elif deployment_score >= 65:
                    recommendation = "[3-STAR] GOOD"
                else:
                    recommendation = "[2-STAR] ACCEPTABLE"
                
                print(f"    {recommendation}")
                
                # Store results
                all_results.append({
                    'Location': location['name'],
                    'Model': model_name,
                    'Size_KB': file_size_kb,
                    'Size_MB': file_size_mb,
                    'Avg_Time_ms': overall_avg_time,
                    'Avg_Confidence': overall_avg_confidence,
                    'English_Time': language_results.get('Pure English', {}).get('avg_time_ms', 0),
                    'Arabic_Time': language_results.get('Pure Arabic', {}).get('avg_time_ms', 0),
                    'Mixed_Time': language_results.get('Code-Switched', {}).get('avg_time_ms', 0),
                    'English_Confidence': language_results.get('Pure English', {}).get('avg_confidence', 0),
                    'Arabic_Confidence': language_results.get('Pure Arabic', {}).get('avg_confidence', 0),
                    'Mixed_Confidence': language_results.get('Code-Switched', {}).get('avg_confidence', 0),
                    'Deployment_Score': deployment_score,
                    'Size_Rating': size_rating,
                    'Speed_Rating': speed_rating,
                    'Deployment_Tier': deployment_tier,
                    'Recommendation': recommendation
                })
        else:
            # No vectorizer, just store size info
            all_results.append({
                'Location': location['name'],
                'Model': model_name,
                'Size_KB': file_size_kb,
                'Size_MB': file_size_mb,
                'Status': 'No Vectorizer Available'
            })

# Generate summary
print("\n\n" + "="*100)
print("COMPREHENSIVE SUMMARY - ALL MODELS")
print("="*100)

if all_results:
    df = pd.DataFrame(all_results)
    
    # Filter only models with full results
    df_full = df[df.get('Deployment_Score', 0) > 0].copy()
    
    if not df_full.empty:
        df_sorted = df_full.sort_values('Deployment_Score', ascending=False)
        
        print("\n" + "="*100)
        print("TOP MODELS RANKING")
        print("="*100)
        
        for idx, row in df_sorted.head(10).iterrows():
            print(f"\n{row['Recommendation']}")
            print(f"Model: {row['Model']} ({row['Location']})")
            print(f"  Score: {row['Deployment_Score']:.1f}/100")
            print(f"  Size: {row['Size_KB']:.2f} KB")
            print(f"  Speed: {row['Avg_Time_ms']:.2f} ms")
            print(f"  Confidence: {row['Avg_Confidence']:.1f}%")
            print(f"  Best For: {row['Deployment_Tier']}")
        
        # Save to CSV
        output_file = 'ALL_MODELS_ANALYSIS_COMPLETE.csv'
        df_sorted.to_csv(output_file, index=False)
        print(f"\n\n[OK] Complete analysis saved to: {output_file}")
    
    # Show all models (including those without full analysis)
    print("\n\n" + "="*100)
    print("ALL MODELS INVENTORY")
    print("="*100)
    
    for idx, row in df.iterrows():
        print(f"\n{row['Location']} - {row['Model']}")
        print(f"  Size: {row['Size_KB']:.2f} KB ({row['Size_MB']:.2f} MB)")
        if 'Deployment_Score' in row and row['Deployment_Score'] > 0:
            print(f"  Score: {row['Deployment_Score']:.1f} | {row['Recommendation']}")
        elif 'Status' in row:
            print(f"  Status: {row['Status']}")

print("\n" + "="*100)
print("ANALYSIS COMPLETE")
print("="*100)
