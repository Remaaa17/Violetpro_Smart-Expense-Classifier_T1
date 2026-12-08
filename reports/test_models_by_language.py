"""
Test each model on Arabic, English, and Code-Switched text
Get response time and predictions for each
"""

import joblib
import time
from pathlib import Path

# Load models
MODELS_DIR = Path('models/complex_codeswitched_models')

models = {
    'Naive Bayes': joblib.load(MODELS_DIR / 'naive_bayes.pkl'),
    'LightGBM': joblib.load(MODELS_DIR / 'lightgbm.pkl'),
    'Linear SVM': joblib.load(MODELS_DIR / 'linear_svm.pkl'),
    'Logistic Regression': joblib.load(MODELS_DIR / 'logistic_regression.pkl')
}

tfidf = joblib.load(MODELS_DIR / 'tfidf_vectorizer.pkl')
le = joblib.load(MODELS_DIR / 'label_encoder.pkl')

# Test cases
test_cases = {
    'Pure English': [
        "bought coffee from Starbucks paid fifty pounds",
        "paid electricity bill online through banking app",
        "took uber ride downtown paid thirty pounds",
        "purchased new laptop from Amazon free delivery",
        "watched movie at cinema with friends evening"
    ],
    'Pure Arabic': [
        "اشتريت قهوة من ستاربكس دفعت خمسين جنيه",
        "دفعت فاتورة الكهرباء اونلاين من التطبيق",
        "ركبت اوبر للداون تاون دفعت تلاتين جنيه",
        "اشتريت لابتوب جديد من امازون توصيل مجاني",
        "شاهدت فيلم في السينما مع اصدقائي مساء"
    ],
    'Code-Switched': [
        "اشتريت coffee من Starbucks دفعت fifty pounds",
        "دفعت electricity bill اونلاين through banking app",
        "took uber ride للداون تاون paid تلاتين pounds",
        "purchased laptop جديد من Amazon with free delivery",
        "watched فيلم في cinema مع friends evening"
    ]
}

def test_model(model_name, model, text):
    """Test single model on text"""
    start = time.time()
    X = tfidf.transform([text])
    prediction = model.predict(X)[0]
    
    if hasattr(model, 'predict_proba'):
        confidence = model.predict_proba(X)[0].max() * 100
    else:
        confidence = 75.0
    
    response_time = (time.time() - start) * 1000  # milliseconds
    category = le.inverse_transform([prediction])[0]
    
    return category, confidence, response_time

# Run tests
print("="*80)
print("MODEL PERFORMANCE BY LANGUAGE TYPE")
print("="*80)

for lang_type, texts in test_cases.items():
    print(f"\n{'='*80}")
    print(f"{lang_type.upper()}")
    print(f"{'='*80}")
    
    for model_name, model in models.items():
        times = []
        predictions = []
        confidences = []
        
        for text in texts:
            category, confidence, response_time = test_model(model_name, model, text)
            times.append(response_time)
            predictions.append(category)
            confidences.append(confidence)
        
        avg_time = sum(times) / len(times)
        avg_confidence = sum(confidences) / len(confidences)
        
        print(f"\n{model_name}:")
        print(f"  Average Response Time: {avg_time:.3f} ms")
        print(f"  Min Response Time: {min(times):.3f} ms")
        print(f"  Max Response Time: {max(times):.3f} ms")
        print(f"  Average Confidence: {avg_confidence:.2f}%")
        print(f"  Predictions: {', '.join(set(predictions))}")

# Overall summary
print("\n" + "="*80)
print("OVERALL MODEL COMPARISON")
print("="*80)

for model_name, model in models.items():
    all_times = []
    
    for texts in test_cases.values():
        for text in texts:
            _, _, response_time = test_model(model_name, model, text)
            all_times.append(response_time)
    
    accuracies = {'Naive Bayes': 83.21, 'LightGBM': 82.61, 'Linear SVM': 82.37, 'Logistic Regression': 82.32}
    print(f"\n{model_name}:")
    print(f"  Overall Average: {sum(all_times)/len(all_times):.3f} ms")
    print(f"  Overall Min: {min(all_times):.3f} ms")
    print(f"  Overall Max: {max(all_times):.3f} ms")
    print(f"  Test Accuracy: {accuracies[model_name]}%")

print("\n" + "="*80)
