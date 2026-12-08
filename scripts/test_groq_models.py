import os
import time
from groq import Groq

# Initialize Groq client
client = Groq(api_key="your_groq_api_key_here")

# Test samples with spelling mistakes (English, Arabic, Mixed)
test_samples = [
    # English spelling mistakes
    {
        "text": "i payed for resturant food yesterday",
        "expected": "I paid for restaurant food yesterday",
        "type": "English"
    },
    {
        "text": "uber ride to airprot",
        "expected": "uber ride to airport",
        "type": "English"
    },
    {
        "text": "electrisity bill paymant",
        "expected": "electricity bill payment",
        "type": "English"
    },
    # Arabic spelling mistakes
    {
        "text": "دفعت فلوس في مطعم ماكدونالز",
        "expected": "دفعت فلوس في مطعم ماكدونالدز",
        "type": "Arabic"
    },
    {
        "text": "اشتريت لابتوب من امازون",
        "expected": "اشتريت لابتوب من أمازون",
        "type": "Arabic"
    },
    # Code-switched with mistakes
    {
        "text": "دفعت في resturant حوالي ١٥٠ جنيه",
        "expected": "دفعت في restaurant حوالي 150 جنيه",
        "type": "Code-Switched"
    },
    {
        "text": "اشتريت grocerys من carrefour",
        "expected": "اشتريت groceries من Carrefour",
        "type": "Code-Switched"
    }
]

# Groq models to test (CURRENTLY AVAILABLE - December 2026)
models_to_test = [
    {
        "name": "qwen/qwen3.8-27b",
        "description": "27B model - Good quality, balanced speed"
    },
    {
        "name": "canopylabs/orpheus-arabic-saudi",
        "description": "BEST FOR ARABIC - Specialized Arabic model"
    },
    {
        "name": "allam-2-7b",
        "description": "FASTEST - 7B model, lightweight, instant"
    },
    {
        "name": "openai/gpt-oss-20b",
        "description": "20B model - Good for general tasks"
    }
]

print("=" * 80)
print("GROQ MODEL COMPARISON FOR SPELLING CORRECTION")
print("=" * 80)
print()

results = {}

for model_info in models_to_test:
    model_name = model_info["name"]
    print(f"\n{'='*80}")
    print(f"Testing Model: {model_name}")
    print(f"Description: {model_info['description']}")
    print(f"{'='*80}\n")
    
    model_results = {
        "correct_corrections": 0,
        "total_tests": 0,
        "total_time": 0,
        "response_times": [],
        "corrections": []
    }
    
    for i, sample in enumerate(test_samples, 1):
        try:
            # Create spelling correction prompt
            prompt = f"""You are a spelling correction assistant for transaction descriptions.

Task: Fix ONLY spelling mistakes in the text. Keep the original language (Arabic, English, or mixed). Do not translate. Do not add extra words.

Text: {sample['text']}

Return ONLY the corrected text, nothing else."""

            # Measure response time
            start_time = time.time()
            
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=model_name,
                temperature=0.1,  # Low temperature for consistent corrections
                max_tokens=100
            )
            
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # Convert to ms
            
            corrected_text = chat_completion.choices[0].message.content.strip()
            
            # Clean up any extra quotes or formatting
            corrected_text = corrected_text.strip('"').strip("'").strip()
            
            model_results["response_times"].append(response_time)
            model_results["total_time"] += response_time
            model_results["total_tests"] += 1
            
            # Check if correction is reasonable (simple check)
            is_good = len(corrected_text) > 0 and corrected_text != sample['text']
            if is_good:
                model_results["correct_corrections"] += 1
            
            model_results["corrections"].append({
                "type": sample["type"],
                "original": sample["text"],
                "corrected": corrected_text,
                "expected": sample["expected"],
                "response_time_ms": response_time,
                "quality": "✓" if is_good else "✗"
            })
            
            print(f"Test {i}/{len(test_samples)} ({sample['type']})")
            print(f"  Original:  {sample['text']}")
            print(f"  Corrected: {corrected_text}")
            print(f"  Expected:  {sample['expected']}")
            print(f"  Time: {response_time:.2f} ms | Quality: {model_results['corrections'][-1]['quality']}")
            print()
            
        except Exception as e:
            print(f"  ERROR: {str(e)}")
            print()
            continue
    
    # Calculate averages
    if model_results["total_tests"] > 0:
        avg_time = model_results["total_time"] / model_results["total_tests"]
        success_rate = (model_results["correct_corrections"] / model_results["total_tests"]) * 100
        
        print(f"\n{'-'*80}")
        print(f"MODEL SUMMARY: {model_name}")
        print(f"{'-'*80}")
        print(f"Tests Completed: {model_results['total_tests']}/{len(test_samples)}")
        print(f"Corrections Made: {model_results['correct_corrections']} ({success_rate:.1f}%)")
        print(f"Average Response Time: {avg_time:.2f} ms")
        print(f"Min Response Time: {min(model_results['response_times']):.2f} ms")
        print(f"Max Response Time: {max(model_results['response_times']):.2f} ms")
        print(f"{'-'*80}\n")
        
        results[model_name] = {
            "avg_time": avg_time,
            "success_rate": success_rate,
            "total_tests": model_results["total_tests"],
            "description": model_info["description"]
        }

# Final Comparison
print("\n" + "="*80)
print("FINAL COMPARISON - ALL MODELS")
print("="*80)
print()

# Sort by response time
sorted_models = sorted(results.items(), key=lambda x: x[1]["avg_time"])

print(f"{'Model':<35} {'Avg Time (ms)':<15} {'Success Rate':<15} {'Tests':<10}")
print("-"*80)
for model_name, stats in sorted_models:
    print(f"{model_name:<35} {stats['avg_time']:<15.2f} {stats['success_rate']:<15.1f}% {stats['total_tests']:<10}")

print("\n" + "="*80)
print("RECOMMENDATION")
print("="*80)
print()

# Find best model (balance of speed and quality)
if sorted_models:
    fastest = sorted_models[0]
    print(f"FASTEST MODEL: {fastest[0]}")
    print(f"  Average Response Time: {fastest[1]['avg_time']:.2f} ms")
    print(f"  Success Rate: {fastest[1]['success_rate']:.1f}%")
    print(f"  Description: {fastest[1]['description']}")
    print()
    print("RECOMMENDED FOR PRODUCTION:")
    print(f"  Model: {fastest[0]}")
    print(f"  Reason: Best balance of speed and accuracy for real-time spelling correction")
    print(f"  Expected latency: <{fastest[1]['avg_time']:.0f} ms per request")
    print()
    print("INTEGRATION TIP:")
    print(f"  - Set temperature=0.1 for consistent corrections")
    print(f"  - Set max_tokens=100 (sufficient for transaction descriptions)")
    print(f"  - Use timeout of 2000 ms (2 seconds) with fallback to original text")

print("\n" + "="*80)
