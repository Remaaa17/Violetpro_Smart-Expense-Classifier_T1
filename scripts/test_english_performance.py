"""
Test ALL models specifically on English-only text
Compare production vs validation vs complex models
"""

import joblib
import time
import numpy as np
from pathlib import Path

# Extended English test samples (more comprehensive)
english_samples = [
    # Transportation
    "paid for uber ride to airport",
    "taxi fare from home to office",
    "bus ticket for monthly pass",
    "subway metro card recharge",
    "parking fee at shopping mall",
    "gas station fuel refill",
    "car maintenance and oil change",
    "flight ticket to new york",
    
    # Food & Dining
    "bought lunch at mcdonalds",
    "dinner at pizza hut restaurant",
    "starbucks coffee and pastry",
    "grocery shopping at walmart",
    "breakfast at dunkin donuts",
    "food delivery from uber eats",
    "bought vegetables from market",
    
    # Shopping
    "bought clothes from zara",
    "purchased laptop from best buy",
    "online shopping on amazon",
    "bought books from bookstore",
    "electronics from apple store",
    
    # Utilities & Bills
    "electricity bill payment",
    "water bill monthly charge",
    "internet service provider bill",
    "mobile phone bill",
    "gas utility payment",
    
    # Entertainment
    "netflix subscription monthly",
    "movie ticket at cinema",
    "spotify premium membership",
    "gym membership fee",
    "concert ticket purchase",
    
    # Income
    "salary deposit from employer",
    "freelance payment received",
    "bonus payment from company",
    "investment dividend received",
    
    # Healthcare
    "doctor consultation fee",
    "pharmacy medicine purchase",
    "hospital bill payment",
    "dental checkup cost",
]

def test_model_set(model_path, vectorizer_path, encoder_path, name):
    """Test a complete model set on English samples"""
    
    print(f"\n{'='*80}")
    print(f"Testing: {name}")
    print(f"{'='*80}")
    
    try:
        # Load model
        model = joblib.load(model_path)
        vectorizer = joblib.load(vectorizer_path)
        encoder = joblib.load(encoder_path)
        
        # Get model size
        model_size = Path(model_path).stat().st_size / 1024
        
        print(f"[OK] Loaded successfully")
        print(f"Model size: {model_size:.2f} KB")
        print(f"Testing on {len(english_samples)} English samples...\n")
        
        confidences = []
        times = []
        correct_predictions = 0
        
        # Expected categories (manual labeling for verification)
        expected = {
            "uber": "Transportation",
            "taxi": "Transportation",
            "bus": "Transportation",
            "subway": "Transportation",
            "parking": "Transportation",
            "gas": "Transportation",
            "car": "Transportation",
            "flight": "Transportation",
            "lunch": "Food & Dining",
            "dinner": "Food & Dining",
            "coffee": "Food & Dining",
            "grocery": "Food & Dining",
            "breakfast": "Food & Dining",
            "food": "Food & Dining",
            "vegetables": "Food & Dining",
            "clothes": "Shopping",
            "laptop": "Shopping",
            "shopping": "Shopping",
            "books": "Shopping",
            "electronics": "Shopping",
            "electricity": "Utilities",
            "water": "Utilities",
            "internet": "Utilities",
            "mobile": "Utilities",
            "netflix": "Entertainment",
            "movie": "Entertainment",
            "spotify": "Entertainment",
            "gym": "Entertainment",
            "concert": "Entertainment",
            "salary": "Income",
            "freelance": "Income",
            "bonus": "Income",
            "investment": "Income",
            "doctor": "Healthcare",
            "pharmacy": "Healthcare",
            "hospital": "Healthcare",
            "dental": "Healthcare",
        }
        
        for text in english_samples:
            start = time.time()
            
            # Predict
            X = vectorizer.transform([text])
            prediction = model.predict(X)[0]
            
            # Get confidence
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(X)[0]
                confidence = max(proba)
            else:
                confidence = 0.0
            
            elapsed = (time.time() - start) * 1000
            
            # Decode category
            if hasattr(encoder, 'inverse_transform'):
                category = encoder.inverse_transform([prediction])[0]
            elif hasattr(encoder, 'classes_'):
                category = encoder.classes_[prediction]
            else:
                category = str(prediction)
            
            confidences.append(confidence)
            times.append(elapsed)
            
            # Check if correct (simple keyword matching)
            is_correct = False
            for keyword, expected_cat in expected.items():
                if keyword in text.lower():
                    if expected_cat.lower() in category.lower() or category.lower() in expected_cat.lower():
                        is_correct = True
                        break
            
            if is_correct:
                correct_predictions += 1
            
            status = "[OK]" if is_correct else "[??]"
            print(f"{status} {text[:45]:45s} -> {category:25s} ({confidence:>5.1%}) [{elapsed:>5.2f}ms]")
        
        # Calculate statistics
        avg_confidence = sum(confidences) / len(confidences)
        avg_time = sum(times) / len(times)
        accuracy = correct_predictions / len(english_samples)
        
        print(f"\n{'-'*80}")
        print(f"RESULTS:")
        print(f"   Average Confidence: {avg_confidence:.1%}")
        print(f"   Average Time: {avg_time:.2f}ms")
        print(f"   Correct Predictions: {correct_predictions}/{len(english_samples)} ({accuracy:.1%})")
        print(f"   Model Size: {model_size:.2f} KB")
        
        return {
            'name': name,
            'avg_confidence': avg_confidence,
            'avg_time': avg_time,
            'accuracy': accuracy,
            'size_kb': model_size
        }
        
    except Exception as e:
        print(f"[X] Error: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    print("="*80)
    print("COMPREHENSIVE ENGLISH-ONLY PERFORMANCE TEST")
    print("="*80)
    print(f"Testing {len(english_samples)} English samples across all model sets\n")
    
    results = []
    
    # Test Production Models
    print("\n" + "="*80)
    print("PRODUCTION MODELS (Full Dataset)")
    print("="*80)
    
    prod_models = [
        ("production/full_dataset_logistic_regression.joblib", "Logistic Regression"),
        ("production/full_dataset_naive_bayes.joblib", "Naive Bayes"),
        ("production/full_dataset_lightgbm.joblib", "LightGBM"),
    ]
    
    for model_file, model_name in prod_models:
        result = test_model_set(
            f"models/{model_file}",
            "models/production/full_dataset_tfidf_vectorizer.joblib",
            "models/production/full_dataset_label_encoder.joblib",
            f"Production - {model_name}"
        )
        if result:
            results.append(result)
    
    # Test Validation Models
    print("\n" + "="*80)
    print("VALIDATION MODELS (1M Dataset)")
    print("="*80)
    
    val_models = [
        ("validation_models/logistic_regression.pkl", "Logistic Regression"),
        ("validation_models/naive_bayes.pkl", "Naive Bayes"),
        ("validation_models/linear_svm.pkl", "Linear SVM"),
        ("validation_models/lightgbm.pkl", "LightGBM"),
    ]
    
    for model_file, model_name in val_models:
        result = test_model_set(
            f"models/{model_file}",
            "models/validation_models/tfidf_vectorizer.pkl",
            "models/validation_models/label_encoder.pkl",
            f"Validation - {model_name}"
        )
        if result:
            results.append(result)
    
    # Test Complex Code-Switched Models
    print("\n" + "="*80)
    print("COMPLEX CODE-SWITCHED MODELS (100K Dataset)")
    print("="*80)
    
    complex_models = [
        ("complex_codeswitched_models/naive_bayes.pkl", "Naive Bayes"),
        ("complex_codeswitched_models/logistic_regression.pkl", "Logistic Regression"),
        ("complex_codeswitched_models/linear_svm.pkl", "Linear SVM"),
    ]
    
    for model_file, model_name in complex_models:
        result = test_model_set(
            f"models/{model_file}",
            "models/complex_codeswitched_models/tfidf_vectorizer.pkl",
            "models/complex_codeswitched_models/label_encoder.pkl",
            f"Complex - {model_name}"
        )
        if result:
            results.append(result)
    
    # Final Comparison
    print("\n\n" + "="*80)
    print("FINAL COMPARISON - ENGLISH PERFORMANCE")
    print("="*80)
    
    if results:
        # Sort by accuracy, then confidence
        results_sorted = sorted(results, key=lambda x: (x['accuracy'], x['avg_confidence']), reverse=True)
        
        print(f"\n{'Rank':<6} {'Model':<40} {'Accuracy':<12} {'Confidence':<12} {'Speed':<12} {'Size':<10}")
        print("-"*100)
        
        for i, r in enumerate(results_sorted, 1):
            medal = "[1st]" if i == 1 else "[2nd]" if i == 2 else "[3rd]" if i == 3 else f"[{i}]"
            print(f"{medal:<6} {r['name']:<40} {r['accuracy']:>6.1%}      {r['avg_confidence']:>6.1%}      {r['avg_time']:>6.2f}ms    {r['size_kb']:>6.1f}KB")
        
        # Best overall
        best = results_sorted[0]
        print(f"\n{'='*80}")
        print(f"**WINNER FOR ENGLISH TEXT: {best['name']}**")
        print(f"{'='*80}")
        print(f"   Accuracy: {best['accuracy']:.1%}")
        print(f"   Confidence: {best['avg_confidence']:.1%}")
        print(f"   Speed: {best['avg_time']:.2f}ms")
        print(f"   Size: {best['size_kb']:.1f}KB")

if __name__ == "__main__":
    main()
