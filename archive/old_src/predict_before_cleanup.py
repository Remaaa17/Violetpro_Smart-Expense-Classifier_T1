"""
Prediction functions for Smart Expense Classifier
Supports: English TF-IDF model, Arabic model, and Transformer model
"""

import joblib
import numpy as np
import re
import os


def preprocess_text(text):
    """Preprocess English text"""
    if not text:
        return ""
    text = str(text).lower()
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = ' '.join(text.split())
    return text


def preprocess_arabic_text(text):
    """Preprocess Arabic text"""
    if not text:
        return ""
    
    text = str(text)
    
    # Normalize Arabic characters
    text = re.sub('[إأآا]', 'ا', text)
    text = re.sub('ى', 'ي', text)
    text = re.sub('ؤ', 'و', text)
    text = re.sub('ئ', 'ي', text)
    text = re.sub('ة', 'ه', text)
    
    # Remove Arabic diacritics
    arabic_diacritics = re.compile("""
                             ّ    | # Tashdid
                             َ    | # Fatha
                             ً    | # Tanwin Fath
                             ُ    | # Damma
                             ٌ    | # Tanwin Damm
                             ِ    | # Kasra
                             ٍ    | # Tanwin Kasr
                             ْ    | # Sukun
                             ـ     # Tatwil/Kashida
                         """, re.VERBOSE)
    text = re.sub(arabic_diacritics, '', text)
    
    # Remove non-Arabic characters
    text = re.sub(r'[^\u0600-\u06FF\s]', ' ', text)
    
    # Remove extra spaces
    text = ' '.join(text.split())
    
    return text.strip()


def predict_english(text, model_path='models/final_expense_classifier.joblib'):
    """
    Predict category for English transaction description
    
    Args:
        text (str): Transaction description
        model_path (str): Path to saved model
    
    Returns:
        dict: category, confidence, and top_3 predictions
    """
    # Load model
    model = joblib.load(model_path)
    
    # Preprocess
    processed_text = preprocess_text(text)
    
    # Predict
    prediction = model.predict([processed_text])[0]
    probabilities = model.predict_proba([processed_text])[0]
    confidence = max(probabilities)
    
    # Top 3
    top_3_idx = np.argsort(probabilities)[-3:][::-1]
    top_3 = [(model.classes_[i], float(probabilities[i])) for i in top_3_idx]
    
    return {
        'category': prediction,
        'confidence': float(confidence),
        'top_3': top_3
    }


def predict_arabic(text, model_path='models/arabic_expense_classifier.joblib'):
    """
    Predict category for Arabic transaction description
    
    Args:
        text (str): Arabic transaction description
        model_path (str): Path to saved model
    
    Returns:
        dict: category, confidence, and top_3 predictions
    """
    # Load model
    model = joblib.load(model_path)
    
    # Preprocess
    processed_text = preprocess_arabic_text(text)
    
    # Predict
    prediction = model.predict([processed_text])[0]
    probabilities = model.predict_proba([processed_text])[0]
    confidence = max(probabilities)
    
    # Top 3
    top_3_idx = np.argsort(probabilities)[-3:][::-1]
    top_3 = [(model.classes_[i], float(probabilities[i])) for i in top_3_idx]
    
    return {
        'category': prediction,
        'confidence': float(confidence),
        'top_3': top_3,
        'language': 'Arabic'
    }


def predict_auto(text, prefer_model='english'):
    """
    Automatic prediction - detects language and uses appropriate model
    
    Args:
        text (str): Transaction description
        prefer_model (str): 'english', 'arabic', or 'transformer'
    
    Returns:
        dict: prediction results
    """
    # Detect if text contains Arabic characters
    has_arabic = bool(re.search(r'[\u0600-\u06FF]', text))
    
    if has_arabic:
        # Use Arabic model
        if os.path.exists('models/arabic_expense_classifier.joblib'):
            return predict_arabic(text)
        else:
            raise FileNotFoundError("Arabic model not found. Train with: python src/train_arabic_pipeline.py")
    
    else:
        # Use English model
        if os.path.exists('models/final_expense_classifier.joblib'):
            return predict_english(text)
        else:
            raise FileNotFoundError("English model not found. Train with: python src/train_complete_pipeline.py")


# Legacy function name for compatibility
def predict(text, model_path='models/final_expense_classifier.joblib'):
    """
    Legacy prediction function (English model only)
    Use predict_auto() for automatic language detection
    """
    return predict_english(text, model_path)


if __name__ == "__main__":
    # Test predictions
    print("="*70)
    print("TESTING PREDICTION FUNCTIONS")
    print("="*70)
    
    # English examples
    print("\nEnglish Predictions:")
    english_examples = [
        "Starbucks Coffee",
        "Uber ride",
        "Amazon purchase",
        "CVS Pharmacy",
        "Electric bill"
    ]
    
    for text in english_examples:
        try:
            result = predict_english(text)
            print(f"\n  Text: {text}")
            print(f"  Category: {result['category']}")
            print(f"  Confidence: {result['confidence']:.2%}")
        except FileNotFoundError as e:
            print(f"\n  Error: {e}")
            break
    
    # Arabic examples (if model exists)
    print("\n" + "="*70)
    print("Arabic Predictions:")
    
    if os.path.exists('models/arabic_expense_classifier.joblib'):
        arabic_examples = [
            "شراء من السوبرماركت",
            "ركبت المترو",
            "دفعت فاتورة الكهرباء"
        ]
        
        for text in arabic_examples:
            try:
                result = predict_arabic(text)
                print(f"\n  Text: {text}")
                print(f"  Category: {result['category']}")
                print(f"  Confidence: {result['confidence']:.2%}")
            except Exception as e:
                print(f"\n  Error: {e}")
                break
    else:
        print("\n  Arabic model not trained yet.")
    
    print("\n" + "="*70)
