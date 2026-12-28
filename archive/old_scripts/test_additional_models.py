"""
Test Arabic and Production Models Performance
"""

import joblib
import time
import json
from pathlib import Path

# Test samples
test_samples = {
    "english": [
        "paid for uber ride to airport",
        "bought groceries at walmart",
        "electricity bill payment",
        "netflix subscription monthly",
        "salary deposit from employer"
    ],
    "arabic": [
        "دفعت فاتورة الكهرباء",
        "اشتريت من كارفور",
        "صرف راتب شهري",
        "دفعت ايجار الشقة",
        "علاج في المستشفى"
    ],
    "code_switched": [
        "دفعت فلوس في McDonald's",
        "اشتريت من Carrefour سوبر ماركت",
        "دفعت Netflix subscription",
        "راتب من الشركة salary",
        "فاتورة electricity bill"
    ]
}

def test_model(model_path, vectorizer_path, label_encoder_path, model_name):
    """Test a model on all language types"""
    
    print(f"\n{'='*60}")
    print(f"Testing: {model_name}")
    print(f"{'='*60}")
    
    # Load model
    try:
        model = joblib.load(model_path)
        vectorizer = joblib.load(vectorizer_path)
        
        # Try to load label encoder (might be .pkl or .joblib)
        try:
            label_encoder = joblib.load(label_encoder_path)
        except:
            # Try alternative extension
            alt_path = str(label_encoder_path).replace('.joblib', '.pkl')
            label_encoder = joblib.load(alt_path)
        
        print(f"✅ Model loaded successfully")
        print(f"📁 Model size: {Path(model_path).stat().st_size / 1024:.2f} KB")
        print(f"📁 Vectorizer size: {Path(vectorizer_path).stat().st_size / 1024:.2f} KB")
        
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        return None
    
    results = {}
    
    for lang_type, samples in test_samples.items():
        print(f"\n{lang_type.upper()} Text:")
        print("-" * 60)
        
        confidences = []
        times = []
        
        for text in samples:
            try:
                start = time.time()
                
                # Vectorize
                X = vectorizer.transform([text])
                
                # Predict
                prediction = model.predict(X)[0]
                
                # Get confidence
                if hasattr(model, 'predict_proba'):
                    proba = model.predict_proba(X)[0]
                    confidence = max(proba)
                else:
                    confidence = 0.0
                
                elapsed = (time.time() - start) * 1000
                
                # Decode category
                try:
                    if hasattr(label_encoder, 'inverse_transform'):
                        category = label_encoder.inverse_transform([prediction])[0]
                    elif hasattr(label_encoder, 'classes_'):
                        category = label_encoder.classes_[prediction]
                    else:
                        category = str(prediction)
                except:
                    category = str(prediction)
                
                confidences.append(confidence)
                times.append(elapsed)
                
                print(f"  {text[:50]:50s} → {category:20s} ({confidence:.1%}) [{elapsed:.2f}ms]")
                
            except Exception as e:
                print(f"  ❌ Error on '{text[:30]}': {e}")
        
        if confidences:
            results[lang_type] = {
                "avg_confidence": sum(confidences) / len(confidences),
                "avg_time_ms": sum(times) / len(times)
            }
            print(f"\n  Average: {results[lang_type]['avg_confidence']:.1%} confidence, {results[lang_type]['avg_time_ms']:.2f}ms")
    
    return results


def main():
    print("Testing Additional Models")
    print("=" * 60)
    
    base_path = Path("models")
    
    all_results = {}
    
    # Test Arabic Models
    print("\n\n" + "="*60)
    print("ARABIC MODELS")
    print("="*60)
    
    # Arabic Model 1: Balanced
    if (base_path / "arabic_models" / "arabic_balanced_classifier.joblib").exists():
        results = test_model(
            base_path / "arabic_models" / "arabic_balanced_classifier.joblib",
            base_path / "arabic_models" / "arabic_balanced_vectorizer.joblib",
            base_path / "arabic_models" / "arabic_balanced_vectorizer.joblib",  # Will handle missing encoder
            "Arabic Balanced Classifier (100% accuracy)"
        )
        if results:
            all_results["arabic_balanced"] = results
    
    # Arabic Model 2: Standard
    if (base_path / "arabic_models" / "arabic_expense_classifier.joblib").exists():
        results = test_model(
            base_path / "arabic_models" / "arabic_expense_classifier.joblib",
            base_path / "arabic_models" / "arabic_tfidf_vectorizer.joblib",
            base_path / "arabic_models" / "arabic_tfidf_vectorizer.joblib",  # Will handle missing encoder
            "Arabic Standard Classifier (96.6% accuracy)"
        )
        if results:
            all_results["arabic_standard"] = results
    
    # Test Production Models
    print("\n\n" + "="*60)
    print("PRODUCTION MODELS (Full Dataset)")
    print("="*60)
    
    # Production: Logistic Regression
    if (base_path / "production" / "full_dataset_logistic_regression.joblib").exists():
        results = test_model(
            base_path / "production" / "full_dataset_logistic_regression.joblib",
            base_path / "production" / "full_dataset_tfidf_vectorizer.joblib",
            base_path / "production" / "full_dataset_label_encoder.joblib",
            "Production Logistic Regression (Full Dataset)"
        )
        if results:
            all_results["production_logistic"] = results
    
    # Production: Naive Bayes
    if (base_path / "production" / "full_dataset_naive_bayes.joblib").exists():
        results = test_model(
            base_path / "production" / "full_dataset_naive_bayes.joblib",
            base_path / "production" / "full_dataset_tfidf_vectorizer.joblib",
            base_path / "production" / "full_dataset_label_encoder.joblib",
            "Production Naive Bayes (Full Dataset)"
        )
        if results:
            all_results["production_naive_bayes"] = results
    
    # Production: LightGBM
    if (base_path / "production" / "full_dataset_lightgbm.joblib").exists():
        results = test_model(
            base_path / "production" / "full_dataset_lightgbm.joblib",
            base_path / "production" / "full_dataset_tfidf_vectorizer.joblib",
            base_path / "production" / "full_dataset_label_encoder.joblib",
            "Production LightGBM (Full Dataset)"
        )
        if results:
            all_results["production_lightgbm"] = results
    
    # Summary
    print("\n\n" + "="*60)
    print("SUMMARY OF ALL ADDITIONAL MODELS")
    print("="*60)
    
    if all_results:
        print("\nModel Performance by Language Type:\n")
        print(f"{'Model':<30} {'English':<15} {'Arabic':<15} {'Code-Switched':<15}")
        print("-" * 75)
        
        for model_name, results in all_results.items():
            en_conf = results.get('english', {}).get('avg_confidence', 0)
            ar_conf = results.get('arabic', {}).get('avg_confidence', 0)
            cs_conf = results.get('code_switched', {}).get('avg_confidence', 0)
            
            print(f"{model_name:<30} {en_conf:>6.1%} ({results.get('english', {}).get('avg_time_ms', 0):>4.1f}ms) "
                  f"{ar_conf:>6.1%} ({results.get('arabic', {}).get('avg_time_ms', 0):>4.1f}ms) "
                  f"{cs_conf:>6.1%} ({results.get('code_switched', {}).get('avg_time_ms', 0):>4.1f}ms)")
        
        # Save results
        with open('additional_models_test_results.json', 'w') as f:
            json.dump(all_results, f, indent=2)
        print("\n✅ Results saved to: additional_models_test_results.json")
    
    else:
        print("❌ No models were successfully tested")


if __name__ == "__main__":
    main()
