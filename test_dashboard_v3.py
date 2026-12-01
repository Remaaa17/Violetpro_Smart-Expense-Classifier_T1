"""
Test script for Dashboard v3
Tests all features before running the full Streamlit app
"""

import sys
from pathlib import Path

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent / 'app'))

# Import functions from fintech_app_v3
from fintech_app_v3 import (
    detect_language,
    get_language_confidence,
    correct_common_mistakes,
    clean_text
)

def test_language_detection():
    """Test language detection functionality"""
    print("=" * 50)
    print("TESTING LANGUAGE DETECTION")
    print("=" * 50)
    
    test_cases = [
        ("Paid 50 EGP at Starbucks", "English"),
        ("دفعت فاتورة الكهرباء", "Arabic"),
        ("دفعت في Starbucks على قهوة", "Mixed"),
        ("اشتريت laptop من Amazon", "Mixed"),
    ]
    
    for text, expected in test_cases:
        detected = detect_language(text)
        confidence = get_language_confidence(text)
        
        status = "✅" if detected == expected else "❌"
        print(f"\n{status} Input: {text}")
        print(f"   Expected: {expected}")
        print(f"   Detected: {detected}")
        print(f"   Confidence: English={confidence['English']:.1f}%, Arabic={confidence['Arabic']:.1f}%, Mixed={confidence['Mixed']:.1f}%")

def test_spelling_correction():
    """Test spelling correction functionality"""
    print("\n" + "=" * 50)
    print("TESTING SPELLING CORRECTION")
    print("=" * 50)
    
    test_cases = [
        ("دفعتت في Starbucks coffe و croisant", ["دفعتت → دفعت", "coffe → coffee", "croisant → croissant"]),
        ("Paid for electrcity bil", ["electrcity → electricity", "bil → bill"]),
        ("اشتريت Samung Galxy من shop", ["Samung → Samsung", "Galxy → Galaxy"]),
        ("Paid at parkng lot", ["parkng → parking"]),
    ]
    
    for text, expected_corrections in test_cases:
        corrected, corrections = correct_common_mistakes(text)
        
        print(f"\n📝 Input: {text}")
        print(f"   Corrected: {corrected}")
        
        if corrections:
            print(f"   Changes: {', '.join(corrections)}")
            status = "✅" if any(c in corrections for c in expected_corrections) else "⚠️"
            print(f"   {status} Expected some of: {expected_corrections}")
        else:
            print(f"   ⚠️ No corrections made")

def test_text_cleaning():
    """Test text cleaning functionality"""
    print("\n" + "=" * 50)
    print("TESTING TEXT CLEANING")
    print("=" * 50)
    
    test_cases = [
        ("Paid   50    EGP   at   Starbucks", "Paid 50 EGP at Starbucks"),
        ("Hello!!!!", "Hello!"),
        ("What???", "What?"),
        ("Extra....spaces", "Extra.spaces"),
    ]
    
    for text, expected in test_cases:
        cleaned = clean_text(text)
        status = "✅" if cleaned == expected else "❌"
        
        print(f"\n{status} Input: '{text}'")
        print(f"   Expected: '{expected}'")
        print(f"   Cleaned: '{cleaned}'")

def test_all_features():
    """Test all features together"""
    print("\n" + "=" * 50)
    print("TESTING COMPLETE PIPELINE")
    print("=" * 50)
    
    test_transactions = [
        "Paid 50 EGP at Starbucks",
        "دفعت فاتورة الكهرباء",
        "دفعتت في Starbucks coffe",
        "اشتريت laptop من Amazn",
        "Paid for electrcity bil and internet",
    ]
    
    for transaction in test_transactions:
        print(f"\n📌 Transaction: {transaction}")
        
        # Clean
        cleaned = clean_text(transaction)
        print(f"   Cleaned: {cleaned}")
        
        # Correct
        corrected, corrections = correct_common_mistakes(cleaned)
        if corrections:
            print(f"   Corrected: {corrected}")
            print(f"   Changes: {', '.join(corrections)}")
        
        # Detect language
        language = detect_language(corrected)
        confidence = get_language_confidence(corrected)
        print(f"   Language: {language}")
        print(f"   EN={confidence['English']:.0f}% AR={confidence['Arabic']:.0f}% Mixed={confidence['Mixed']:.0f}%")

def main():
    """Run all tests"""
    print("\n" + "🧪 " * 20)
    print("DASHBOARD V3 - FEATURE TESTS")
    print("🧪 " * 20 + "\n")
    
    try:
        test_language_detection()
        test_spelling_correction()
        test_text_cleaning()
        test_all_features()
        
        print("\n" + "=" * 50)
        print("✅ ALL TESTS COMPLETED")
        print("=" * 50)
        print("\nReady to run Streamlit app:")
        print("streamlit run app/fintech_app_v3.py --server.port 8504")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
