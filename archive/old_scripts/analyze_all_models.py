"""
Comprehensive Model Analysis Script
Analyzes ALL trained models for size, performance, deployment readiness
"""

import os
import pickle
import time
import numpy as np
import pandas as pd
from pathlib import Path

print("="*100)
print("COMPREHENSIVE MODEL ANALYSIS - ALL TRAINED MODELS")
print("="*100)
print()

# Define model directories
model_dirs = {
    'Complex Code-Switched (100K)': 'models/complex_codeswitched_models',
    'Validation (1M Dataset)': 'models/validation_models',
}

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

all_results = []

# Analyze each model directory
for dataset_name, model_dir in model_dirs.items():
    print(f"\n{'='*100}")
    print(f"DATASET: {dataset_name}")
    print(f"Location: {model_dir}")
    print(f"{'='*100}\n")
    
    if not os.path.exists(model_dir):
        print(f"[ERROR] Directory not found: {model_dir}")
        continue
    
    # Get all files in directory
    files = os.listdir(model_dir)
    model_files = [f for f in files if f.endswith('.pkl') and f not in ['tfidf_vectorizer.pkl', 'label_encoder.pkl']]
    
    print(f"Models found: {len(model_files)}")
    print(f"Files: {', '.join(model_files)}\n")
    
    # Load vectorizer and label encoder
    try:
        vectorizer_path = os.path.join(model_dir, 'tfidf_vectorizer.pkl')
        encoder_path = os.path.join(model_dir, 'label_encoder.pkl')
        
        import joblib
        
        try:
            vectorizer = joblib.load(vectorizer_path)
            label_encoder = joblib.load(encoder_path)
        except:
            with open(vectorizer_path, 'rb') as f:
                vectorizer = pickle.load(f, encoding='latin1')
            with open(encoder_path, 'rb') as f:
                label_encoder = pickle.load(f, encoding='latin1')
        
        print(f"[OK] Loaded TF-IDF vectorizer (features: {len(vectorizer.get_feature_names_out())})")
        print(f"[OK] Loaded label encoder (classes: {len(label_encoder.classes_)})")
        print(f"  Categories: {', '.join(label_encoder.classes_)}\n")
    except Exception as e:
        print(f"[ERROR] Failed to load vectorizer/encoder: {e}\n")
        continue
    
    # Analyze each model
    for model_file in sorted(model_files):
        model_path = os.path.join(model_dir, model_file)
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
            import joblib
            try:
                model = joblib.load(model_path)
            except:
                with open(model_path, 'rb') as f:
                    model = pickle.load(f, encoding='latin1')
            print(f"[OK] Model loaded successfully")
        except Exception as e:
            print(f"[ERROR] Failed to load model: {e}")
            continue
        
        # Test on different language types
        language_results = {}
        
        for lang_type, samples in test_data.items():
            print(f"\n  Testing on {lang_type}:")
            
            response_times = []
            predictions = []
            confidences = []
            
            for sample in samples:
                try:
                    # Transform text
                    X = vectorizer.transform([sample])
                    
                    # Predict with timing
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
                    print(f"    [ERROR] Error: {e}")
                    continue
            
            # Calculate stats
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
        all_times = [v['avg_time_ms'] for v in language_results.values()]
        all_confidences = [v['avg_confidence'] for v in language_results.values()]
        
        overall_avg_time = np.mean(all_times) if all_times else 0
        overall_avg_confidence = np.mean(all_confidences) if all_confidences else 0
        
        print(f"\n  OVERALL PERFORMANCE:")
        print(f"    Average Response Time (all languages): {overall_avg_time:.2f} ms")
        print(f"    Average Confidence (all languages): {overall_avg_confidence:.1f}%")
        
        # Deployment readiness
        print(f"\n  DEPLOYMENT ANALYSIS:")
        
        # Size category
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
        
        # Speed category
        if overall_avg_time < 5:
            speed_rating = "Excellent (< 5 ms)"
        elif overall_avg_time < 10:
            speed_rating = "Very Good (< 10 ms)"
        elif overall_avg_time < 50:
            speed_rating = "Good (< 50 ms)"
        else:
            speed_rating = "Acceptable (> 50 ms)"
        
        print(f"    Speed Rating: {speed_rating}")
        
        # Overall deployment score
        size_score = 100 if file_size_kb < 100 else (500 / file_size_kb * 100 if file_size_kb < 500 else 50)
        speed_score = 100 if overall_avg_time < 5 else (20 / overall_avg_time * 100 if overall_avg_time < 20 else 50)
        confidence_score = overall_avg_confidence
        
        deployment_score = (size_score * 0.3 + speed_score * 0.3 + confidence_score * 0.4)
        
        print(f"    Deployment Score: {deployment_score:.1f}/100")
        
        if deployment_score >= 85:
            recommendation = "[5-STAR] HIGHLY RECOMMENDED for production"
        elif deployment_score >= 75:
            recommendation = "[4-STAR] RECOMMENDED for production"
        elif deployment_score >= 65:
            recommendation = "[3-STAR] GOOD for production"
        else:
            recommendation = "[2-STAR] ACCEPTABLE for production"
        
        print(f"    {recommendation}")
        
        # Store results
        all_results.append({
            'Dataset': dataset_name,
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

# Create summary report
print("\n\n" + "="*100)
print("COMPREHENSIVE SUMMARY - ALL MODELS COMPARISON")
print("="*100)

if all_results:
    df = pd.DataFrame(all_results)
    
    # Sort by deployment score
    df_sorted = df.sort_values('Deployment_Score', ascending=False)
    
    print("\n" + "="*100)
    print("RANKING BY DEPLOYMENT SCORE")
    print("="*100)
    
    for idx, row in df_sorted.iterrows():
        print(f"\n{row['Recommendation']}")
        print(f"Model: {row['Model']} ({row['Dataset']})")
        print(f"  Deployment Score: {row['Deployment_Score']:.1f}/100")
        print(f"  Size: {row['Size_KB']:.2f} KB ({row['Size_Rating']})")
        print(f"  Speed: {row['Avg_Time_ms']:.2f} ms ({row['Speed_Rating']})")
        print(f"  Confidence: {row['Avg_Confidence']:.1f}%")
        print(f"  Best For: {row['Deployment_Tier']}")
    
    # Language-specific performance
    print("\n\n" + "="*100)
    print("PERFORMANCE BY LANGUAGE TYPE")
    print("="*100)
    
    print("\n[EN] ENGLISH TEXT PERFORMANCE:")
    df_english = df_sorted[['Model', 'Dataset', 'English_Time', 'English_Confidence']].copy()
    df_english = df_english.sort_values('English_Time')
    for idx, row in df_english.head(5).iterrows():
        print(f"  {row['Model']:20s} {row['English_Time']:6.2f} ms | {row['English_Confidence']:5.1f}% confidence")
    
    print("\n[AR] ARABIC TEXT PERFORMANCE:")
    df_arabic = df_sorted[['Model', 'Dataset', 'Arabic_Time', 'Arabic_Confidence']].copy()
    df_arabic = df_arabic.sort_values('Arabic_Time')
    for idx, row in df_arabic.head(5).iterrows():
        print(f"  {row['Model']:20s} {row['Arabic_Time']:6.2f} ms | {row['Arabic_Confidence']:5.1f}% confidence")
    
    print("\n[MIX] CODE-SWITCHED TEXT PERFORMANCE:")
    df_mixed = df_sorted[['Model', 'Dataset', 'Mixed_Time', 'Mixed_Confidence']].copy()
    df_mixed = df_mixed.sort_values('Mixed_Time')
    for idx, row in df_mixed.head(5).iterrows():
        print(f"  {row['Model']:20s} {row['Mixed_Time']:6.2f} ms | {row['Mixed_Confidence']:5.1f}% confidence")
    
    # Deployment recommendations
    print("\n\n" + "="*100)
    print("DEPLOYMENT RECOMMENDATIONS BY USE CASE")
    print("="*100)
    
    # Serverless (AWS Lambda, Azure Functions)
    print("\n[SERVERLESS] AWS Lambda, Azure Functions, Vercel")
    print("   Requirements: Small size (<250 MB), fast cold start (<100ms), low memory")
    serverless_candidates = df_sorted[df_sorted['Size_KB'] < 500].head(3)
    for idx, row in serverless_candidates.iterrows():
        print(f"   + {row['Model']} - {row['Size_KB']:.0f} KB, {row['Avg_Time_ms']:.1f} ms")
    
    # Edge Computing
    print("\n[EDGE] Mobile, IoT, Edge Devices")
    print("   Requirements: Very small size (<100 KB), instant response, low power")
    edge_candidates = df_sorted[df_sorted['Size_KB'] < 100].head(3)
    for idx, row in edge_candidates.iterrows():
        print(f"   + {row['Model']} - {row['Size_KB']:.0f} KB, {row['Avg_Time_ms']:.1f} ms")
    
    # Cloud Server
    print("\n[CLOUD] EC2, DigitalOcean, Heroku")
    print("   Requirements: Best accuracy, reasonable speed, scalable")
    cloud_candidates = df_sorted.head(3)
    for idx, row in cloud_candidates.iterrows():
        print(f"   + {row['Model']} - Score: {row['Deployment_Score']:.1f}, {row['Avg_Confidence']:.1f}% confidence")
    
    # High-Traffic API
    print("\n[HIGH-TRAFFIC] 1000+ req/sec")
    print("   Requirements: Fastest response time, horizontal scaling, low latency")
    fast_candidates = df_sorted.sort_values('Avg_Time_ms').head(3)
    for idx, row in fast_candidates.iterrows():
        print(f"   + {row['Model']} - {row['Avg_Time_ms']:.2f} ms, {row['Size_KB']:.0f} KB")
    
    # Arabic-focused
    print("\n[ARABIC-FOCUSED] Best performance on Arabic text")
    print("   Requirements: Best performance on Arabic text")
    arabic_candidates = df_sorted.sort_values('Arabic_Confidence', ascending=False).head(3)
    for idx, row in arabic_candidates.iterrows():
        print(f"   + {row['Model']} - {row['Arabic_Confidence']:.1f}% confidence, {row['Arabic_Time']:.2f} ms")
    
    # Save to CSV
    output_file = 'MODEL_ANALYSIS_COMPLETE.csv'
    df_sorted.to_csv(output_file, index=False)
    print(f"\n\n[OK] Full analysis saved to: {output_file}")

print("\n" + "="*100)
print("ANALYSIS COMPLETE")
print("="*100)
