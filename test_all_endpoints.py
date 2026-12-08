"""
Test all API endpoints with examples
Smart Expense Classifier API
"""

import requests
import json
from colorama import init, Fore, Style

# Initialize colorama for colored output
init(autoreset=True)

BASE_URL = "http://localhost:8000"


def print_section(title):
    """Print section header"""
    print(f"\n{'=' * 60}")
    print(f"{Fore.CYAN}{title}")
    print('=' * 60)


def print_result(endpoint, response):
    """Print response result"""
    print(f"\n{Fore.YELLOW}Endpoint: {endpoint}")
    
    if response.status_code == 200:
        data = response.json()
        
        if 'data' in data and data['data']:
            result = data['data']
            
            # Batch response
            if 'results' in result:
                print(f"{Fore.GREEN}✓ Success - Batch Results:")
                for item in result['results']:
                    print(f"  - {item['id']}: {item['category']} ({item['confidence']:.2%}, {item['language']})")
                print(f"  Total time: {result['total_time_ms']:.2f}ms")
                print(f"  Avg per transaction: {result['avg_time_per_transaction_ms']:.2f}ms")
            
            # Single prediction
            elif 'category' in result:
                print(f"{Fore.GREEN}✓ Success:")
                print(f"  Category: {result['category']}")
                print(f"  Confidence: {result['confidence']:.2%}")
                print(f"  Language: {result['language']}")
                print(f"  Time: {result['processing_time_ms']:.2f}ms")
                
                if result.get('corrected_text') != result.get('original_text'):
                    print(f"  Original: {result['original_text']}")
                    print(f"  Corrected: {result['corrected_text']}")
            
            else:
                print(f"{Fore.GREEN}✓ Response: {json.dumps(result, indent=2)}")
        
        else:
            print(f"{Fore.GREEN}✓ Response: {json.dumps(data, indent=2)}")
    
    else:
        print(f"{Fore.RED}✗ Error {response.status_code}: {response.text}")


def test_health():
    """Test health endpoint"""
    print_section("1. Health Check")
    response = requests.get(f"{BASE_URL}/api/v1/health")
    print_result("GET /api/v1/health", response)


def test_default_predict():
    """Test default prediction endpoint"""
    print_section("2. Default Prediction (Universal Model)")
    
    examples = [
        "bought coffee for 50 riyals",
        "paid rent 2000",
        "grocery shopping at Carrefour"
    ]
    
    for text in examples:
        response = requests.post(
            f"{BASE_URL}/api/v1/predict",
            json={"text": text, "enable_spelling_correction": False}
        )
        print_result(f"POST /api/v1/predict", response)


def test_english_predict():
    """Test English-optimized endpoint"""
    print_section("3. English-Optimized Prediction")
    
    examples = [
        "paid 50 dollars for taxi",
        "electricity bill payment",
        "watched movie at cinema"
    ]
    
    for text in examples:
        response = requests.post(
            f"{BASE_URL}/api/v1/predict/english",
            json={"text": text, "enable_spelling_correction": False}
        )
        print_result(f"POST /api/v1/predict/english", response)


def test_arabic_predict():
    """Test Arabic-optimized endpoint"""
    print_section("4. Arabic-Optimized Prediction")
    
    examples = [
        "دفعت 100 ريال في مطعم",
        "اشتريت ملابس من المول",
        "دفعت فاتورة الكهرباء"
    ]
    
    for text in examples:
        response = requests.post(
            f"{BASE_URL}/api/v1/predict/arabic",
            json={"text": text, "enable_spelling_correction": False}
        )
        print_result(f"POST /api/v1/predict/arabic", response)


def test_mixed_predict():
    """Test mixed language endpoint"""
    print_section("5. Mixed Language (Code-Switched) Prediction")
    
    examples = [
        "دفعت فلوس في McDonald's",
        "اشتريت coffee من Starbucks",
        "paid 200 ريال for shopping"
    ]
    
    for text in examples:
        response = requests.post(
            f"{BASE_URL}/api/v1/predict/mixed",
            json={"text": text, "enable_spelling_correction": False}
        )
        print_result(f"POST /api/v1/predict/mixed", response)


def test_batch_predict():
    """Test batch prediction endpoint"""
    print_section("6. Batch Prediction")
    
    transactions = [
        {"id": "txn_001", "text": "bought coffee"},
        {"id": "txn_002", "text": "دفعت taxi"},
        {"id": "txn_003", "text": "paid electricity bill"},
        {"id": "txn_004", "text": "watched movie"},
        {"id": "txn_005", "text": "اشتريت groceries"}
    ]
    
    response = requests.post(
        f"{BASE_URL}/api/v1/predict/batch",
        json={
            "transactions": transactions,
            "enable_spelling_correction": False
        }
    )
    print_result(f"POST /api/v1/predict/batch", response)


def test_categories():
    """Test categories endpoint"""
    print_section("7. Get Available Categories")
    response = requests.get(f"{BASE_URL}/api/v1/categories")
    print_result("GET /api/v1/categories", response)


def test_models():
    """Test models endpoint"""
    print_section("8. Get Model Information")
    response = requests.get(f"{BASE_URL}/api/v1/models")
    print_result("GET /api/v1/models", response)


def test_spelling_correction():
    """Test spelling correction"""
    print_section("9. Spelling Correction (AI-Powered)")
    
    examples = [
        "bought coffe at starbcks",  # English with typos
        "paid elctricity bil",
        "دفعت فلس في مطعم"  # Arabic with typo
    ]
    
    for text in examples:
        response = requests.post(
            f"{BASE_URL}/api/v1/predict",
            json={"text": text, "enable_spelling_correction": True}
        )
        print_result(f"POST /api/v1/predict (with spelling)", response)


def main():
    """Run all tests"""
    print(f"\n{Fore.CYAN}{'=' * 60}")
    print(f"{Fore.CYAN}Smart Expense Classifier API - Complete Test Suite")
    print(f"{Fore.CYAN}{'=' * 60}")
    
    try:
        # Test all endpoints
        test_health()
        test_default_predict()
        test_english_predict()
        test_arabic_predict()
        test_mixed_predict()
        test_batch_predict()
        test_categories()
        test_models()
        test_spelling_correction()
        
        print(f"\n{Fore.GREEN}{'=' * 60}")
        print(f"{Fore.GREEN}✓ All tests completed!")
        print(f"{Fore.GREEN}{'=' * 60}\n")
        
    except requests.exceptions.ConnectionError:
        print(f"\n{Fore.RED}✗ Error: Cannot connect to API at {BASE_URL}")
        print(f"{Fore.YELLOW}Make sure the API is running: python start_api.py")
    except Exception as e:
        print(f"\n{Fore.RED}✗ Unexpected error: {e}")


if __name__ == "__main__":
    main()
