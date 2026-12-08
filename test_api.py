"""
Test script for the FastAPI application
"""

import requests
import json
import time

# API Configuration
BASE_URL = "http://localhost:8000"
API_KEY = "your_api_key_here"  # Optional

def test_health():
    """Test health endpoint"""
    print("\n" + "="*60)
    print("Testing Health Endpoint")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/api/v1/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200

def test_predict(text, enable_spelling=False):
    """Test single prediction"""
    print("\n" + "="*60)
    print(f"Testing Prediction: {text}")
    print("="*60)
    
    payload = {
        "text": text,
        "enable_spelling_correction": enable_spelling
    }
    
    headers = {"Content-Type": "application/json"}
    # if API_KEY:
    #     headers["X-API-Key"] = API_KEY
    
    start = time.time()
    response = requests.post(
        f"{BASE_URL}/api/v1/predict",
        json=payload,
        headers=headers
    )
    elapsed = (time.time() - start) * 1000
    
    print(f"Status Code: {response.status_code}")
    print(f"Time: {elapsed:.2f}ms")
    
    if response.status_code == 200:
        data = response.json()
        if data['success']:
            result = data['data']
            print(f"\nCategory: {result['category']}")
            print(f"Confidence: {result['confidence']:.1%}")
            print(f"Language: {result['language']}")
            print(f"Processing Time: {result['processing_time_ms']:.2f}ms")
            print(f"\nTop 3 Predictions:")
            for pred in result['top_3_predictions']:
                print(f"  - {pred['category']}: {pred['confidence']:.1%}")
        else:
            print(f"Error: {data['error']}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200

def test_batch_predict():
    """Test batch prediction"""
    print("\n" + "="*60)
    print("Testing Batch Prediction")
    print("="*60)
    
    payload = {
        "transactions": [
            {"id": "txn_001", "text": "paid for uber ride"},
            {"id": "txn_002", "text": "دفعت electricity bill"},
            {"id": "txn_003", "text": "bought groceries at walmart"},
            {"id": "txn_004", "text": "دفعت فلوس في McDonald's"},
            {"id": "txn_005", "text": "netflix subscription monthly"}
        ],
        "enable_spelling_correction": False
    }
    
    headers = {"Content-Type": "application/json"}
    
    start = time.time()
    response = requests.post(
        f"{BASE_URL}/api/v1/predict/batch",
        json=payload,
        headers=headers
    )
    elapsed = (time.time() - start) * 1000
    
    print(f"Status Code: {response.status_code}")
    print(f"Time: {elapsed:.2f}ms")
    
    if response.status_code == 200:
        data = response.json()
        if data['success']:
            results = data['data']['results']
            print(f"\nProcessed {len(results)} transactions:")
            print(f"Total Time: {data['data']['total_time_ms']:.2f}ms")
            print(f"Avg Time: {data['data']['avg_time_per_transaction_ms']:.2f}ms\n")
            
            for result in results:
                print(f"  {result['id']}: {result['category']} ({result['confidence']:.1%})")
        else:
            print(f"Error: {data['error']}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200

def test_categories():
    """Test categories endpoint"""
    print("\n" + "="*60)
    print("Testing Categories Endpoint")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/api/v1/categories")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\nTotal Categories: {data['total']}")
        print("Categories:")
        for i, category in enumerate(data['categories'], 1):
            print(f"  {i}. {category}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200

def test_models():
    """Test models endpoint"""
    print("\n" + "="*60)
    print("Testing Models Endpoint")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/api/v1/models")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200

def main():
    """Run all tests"""
    print("="*60)
    print("Smart Expense Classifier API - Test Suite")
    print("="*60)
    print(f"Testing API at: {BASE_URL}")
    
    tests_passed = 0
    tests_total = 0
    
    # Test 1: Health
    tests_total += 1
    if test_health():
        tests_passed += 1
    
    # Test 2: Categories
    tests_total += 1
    if test_categories():
        tests_passed += 1
    
    # Test 3: Models
    tests_total += 1
    if test_models():
        tests_passed += 1
    
    # Test 4-8: Single predictions
    test_cases = [
        "paid for uber ride",
        "دفعت فاتورة الكهرباء",
        "دفعت فلوس في McDonald's",
        "bought laptop from best buy",
        "netflix subscription"
    ]
    
    for text in test_cases:
        tests_total += 1
        if test_predict(text):
            tests_passed += 1
    
    # Test 9: Batch prediction
    tests_total += 1
    if test_batch_predict():
        tests_passed += 1
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Tests Passed: {tests_passed}/{tests_total}")
    print(f"Success Rate: {tests_passed/tests_total:.1%}")
    
    if tests_passed == tests_total:
        print("\n✓ All tests passed!")
    else:
        print(f"\n⚠ {tests_total - tests_passed} test(s) failed")

if __name__ == "__main__":
    main()
