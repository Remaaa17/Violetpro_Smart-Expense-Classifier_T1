"""
Test Spelling Correction Fallback Logic
"""

from src.spelling_correction import SpellingCorrector

print("="*80)
print("TESTING FALLBACK LOGIC (Model Disabled)")
print("="*80)
print()

corrector = SpellingCorrector()

test_samples = [
    "i payed for resturant food yesterday",
    "uber ride to airprot",
    "electrisity bill paymant",
    "grocerys from carrefour",
    "paid for netflix subscription",
]

print("SCENARIO 1: Model Enabled (Normal Operation)")
print("-"*80)
for text in test_samples[:2]:
    result = corrector.correct(text, enable_model=True)
    print(f"Input:  {text}")
    print(f"Output: {result['corrected_text']}")
    print(f"Method: {result['method_used']}")
    print(f"Time:   {result['response_time_ms']:.2f} ms")
    print()

print("\n" + "="*80)
print("SCENARIO 2: Model Disabled (Fallback to Logic)")
print("-"*80)
for text in test_samples:
    result = corrector.correct(text, enable_model=False)
    print(f"Input:  {text}")
    print(f"Output: {result['corrected_text']}")
    print(f"Method: {result['method_used']}")
    print(f"Confidence: {result['confidence']:.2f}")
    if result['corrections_made']:
        print(f"Changes: {', '.join(result['corrections_made'])}")
    print()

print("="*80)
print("SCENARIO 3: Simulate API Failure")
print("-"*80)

# Temporarily break the client to test fallback
corrector.groq_available = False

for text in test_samples[:3]:
    result = corrector.correct(text, enable_model=True)
    print(f"Input:  {text}")
    print(f"Output: {result['corrected_text']}")
    print(f"Method: {result['method_used']} (auto-fallback)")
    print(f"Confidence: {result['confidence']:.2f}")
    print()

print("="*80)
stats = corrector.get_stats()
print("FINAL STATISTICS")
print("="*80)
print(f"Total corrections: {stats['total_corrections']}")
print(f"Groq successes: {stats['groq_success']}")
print(f"Fallback used: {stats['fallback_used']} ({stats['fallback_rate']:.1f}%)")
print(f"Average response time: {stats['avg_response_time_ms']:.2f} ms")
print("="*80)
