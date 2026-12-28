"""
Spelling Correction Module with Two-Layer Fallback System
==========================================================

Layer 1: Groq AI Model (allam-2-7b) - Primary correction
Layer 2: Logic-based correction - Fallback if API fails

Usage:
    from src.spelling_correction import SpellingCorrector
    
    corrector = SpellingCorrector()
    result = corrector.correct("i payed for resturant")
    
    print(result['corrected_text'])    # "I paid for restaurant"
    print(result['method_used'])       # "groq_model" or "logic_fallback"
    print(result['confidence'])        # 0.0 to 1.0
"""

import os
import time
import re
from typing import Dict, Tuple
from groq import Groq


class SpellingCorrector:
    """
    Two-layer spelling correction system:
    1. Groq AI model (allam-2-7b) - Fast and accurate
    2. Logic-based fallback - Dictionary + rules
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize spelling corrector with Groq API
        
        Args:
            api_key: Groq API key (defaults to environment variable)
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY", "your_groq_api_key_here")
        self.model_name = "allam-2-7b"  # Fastest model (185ms avg)
        self.timeout = 2000  # 2 seconds timeout
        
        # Initialize Groq client
        try:
            self.client = Groq(api_key=self.api_key)
            self.groq_available = True
        except Exception as e:
            print(f"Warning: Groq client initialization failed: {e}")
            self.groq_available = False
        
        # Common spelling mistakes dictionary (English)
        self.spelling_dict_en = {
            # Common typos in transaction descriptions
            'payed': 'paid',
            'payd': 'paid',
            'resturant': 'restaurant',
            'restaurent': 'restaurant',
            'restuarant': 'restaurant',
            'airprot': 'airport',
            'ariport': 'airport',
            'electrisity': 'electricity',
            'electricty': 'electricity',
            'paymant': 'payment',
            'paymeent': 'payment',
            'grocerys': 'groceries',
            'grocerries': 'groceries',
            'uber': 'Uber',
            'mcdonalds': 'McDonalds',
            'macdonald': 'McDonald',
            'carrefour': 'Carrefour',
            'carefour': 'Carrefour',
            'amazon': 'Amazon',
            'amazone': 'Amazon',
            'netflix': 'Netflix',
            'recieved': 'received',
            'reciept': 'receipt',
            'recieve': 'receive',
            'tomorow': 'tomorrow',
            'tommorrow': 'tomorrow',
            'occured': 'occurred',
            'seperate': 'separate',
            'definately': 'definitely',
            'wierd': 'weird',
            'untill': 'until',
            'basicly': 'basically',
            'calender': 'calendar',
            'occassion': 'occasion',
            'accomodate': 'accommodate',
            'begining': 'beginning',
            'beleive': 'believe',
            'buisness': 'business',
            'cieling': 'ceiling',
            'comming': 'coming',
            'commited': 'committed',
            'concious': 'conscious',
            'enviroment': 'environment',
            'existance': 'existence',
            'familar': 'familiar',
            'finaly': 'finally',
            'foriegn': 'foreign',
            'goverment': 'government',
            'grammer': 'grammar',
            'happend': 'happened',
            'independant': 'independent',
            'intresting': 'interesting',
            'occurance': 'occurrence',
            'prefered': 'preferred',
            'reccomend': 'recommend',
            'succesful': 'successful',
            'suprised': 'surprised',
            'thier': 'their',
            'untill': 'until',
            'wierd': 'weird',
        }
        
        # Common Arabic spelling mistakes
        self.spelling_dict_ar = {
            'ماكدونالز': 'ماكدونالدز',
            'امازون': 'أمازون',
            'كارفور': 'كارفور',
            'اوبر': 'أوبر',
            'نتفلكس': 'نتفليكس',
        }
        
        # Statistics
        self.stats = {
            'total_corrections': 0,
            'groq_success': 0,
            'groq_failures': 0,
            'fallback_used': 0,
            'avg_response_time_ms': 0,
            'total_response_time': 0
        }
    
    def correct(self, text: str, enable_model: bool = True) -> Dict:
        """
        Correct spelling in text using two-layer approach
        
        Args:
            text: Input text with potential spelling errors
            enable_model: If False, skip Groq model and use logic only
        
        Returns:
            Dict with:
                - original_text: Original input
                - corrected_text: Corrected output
                - method_used: 'groq_model', 'logic_fallback', or 'no_correction'
                - corrections_made: List of corrections
                - confidence: 0.0 to 1.0
                - response_time_ms: Time taken
                - error: Error message if any
        """
        start_time = time.time()
        
        result = {
            'original_text': text,
            'corrected_text': text,
            'method_used': 'no_correction',
            'corrections_made': [],
            'confidence': 0.0,
            'response_time_ms': 0,
            'error': None
        }
        
        # Empty or very short text - no correction needed
        if not text or len(text.strip()) < 3:
            result['response_time_ms'] = (time.time() - start_time) * 1000
            return result
        
        # Layer 1: Try Groq AI Model first
        if enable_model and self.groq_available:
            model_result = self._correct_with_groq(text)
            if model_result['success']:
                result['corrected_text'] = model_result['corrected_text']
                result['method_used'] = 'groq_model'
                result['confidence'] = model_result['confidence']
                result['corrections_made'] = self._get_corrections(text, model_result['corrected_text'])
                result['response_time_ms'] = (time.time() - start_time) * 1000
                
                self.stats['groq_success'] += 1
                self._update_stats(result['response_time_ms'])
                return result
            else:
                # Groq failed, fall back to logic
                result['error'] = model_result.get('error', 'Groq API failed')
                self.stats['groq_failures'] += 1
        
        # Layer 2: Logic-based fallback
        logic_result = self._correct_with_logic(text)
        result['corrected_text'] = logic_result['corrected_text']
        result['method_used'] = 'logic_fallback'
        result['confidence'] = logic_result['confidence']
        result['corrections_made'] = logic_result['corrections_made']
        result['response_time_ms'] = (time.time() - start_time) * 1000
        
        self.stats['fallback_used'] += 1
        self._update_stats(result['response_time_ms'])
        
        return result
    
    def _correct_with_groq(self, text: str) -> Dict:
        """
        Correct spelling using Groq AI model (Layer 1)
        
        Args:
            text: Input text
        
        Returns:
            Dict with success status and corrected text
        """
        try:
            prompt = f"""You are a spelling correction assistant for transaction descriptions.

Task: Fix ONLY spelling mistakes in the text. Keep the original language (Arabic, English, or mixed). Do not translate. Do not add extra words. Do not change capitalization unless it's clearly wrong.

Text: {text}

Return ONLY the corrected text, nothing else."""
            
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model_name,
                temperature=0.1,  # Low temperature for consistency
                max_tokens=100,
                timeout=self.timeout / 1000  # Convert to seconds
            )
            
            corrected_text = chat_completion.choices[0].message.content.strip()
            
            # Clean up any extra quotes or formatting
            corrected_text = corrected_text.strip('"').strip("'").strip()
            
            # Calculate confidence based on changes made
            confidence = 0.9 if corrected_text != text else 0.5
            
            return {
                'success': True,
                'corrected_text': corrected_text,
                'confidence': confidence
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'corrected_text': text,
                'confidence': 0.0
            }
    
    def _correct_with_logic(self, text: str) -> Dict:
        """
        Correct spelling using dictionary and rules (Layer 2 - Fallback)
        
        Args:
            text: Input text
        
        Returns:
            Dict with corrected text and corrections made
        """
        corrected = text
        corrections = []
        
        # Split into words
        words = text.split()
        corrected_words = []
        
        for word in words:
            original_word = word
            corrected_word = word
            
            # Remove punctuation for checking
            word_clean = re.sub(r'[^\w\s]', '', word).lower()
            
            # Check English dictionary
            if word_clean in self.spelling_dict_en:
                corrected_word = word.replace(word_clean, self.spelling_dict_en[word_clean])
                corrections.append(f"{original_word} → {corrected_word}")
            
            # Check Arabic dictionary
            elif word_clean in self.spelling_dict_ar:
                corrected_word = word.replace(word_clean, self.spelling_dict_ar[word_clean])
                corrections.append(f"{original_word} → {corrected_word}")
            
            # Common patterns
            else:
                # Double letter mistakes (e.g., "occurence" -> "occurrence")
                if re.search(r'([a-z])\1{3,}', word_clean):  # 3+ repeated letters
                    corrected_word = re.sub(r'([a-z])\1{2,}', r'\1\1', word)
                    corrections.append(f"{original_word} → {corrected_word} (repeated letters)")
                
                # Capitalize first letter if sentence start
                elif corrected_words == [] and word_clean:
                    corrected_word = word[0].upper() + word[1:] if len(word) > 1 else word.upper()
                    if corrected_word != original_word:
                        corrections.append(f"{original_word} → {corrected_word} (capitalization)")
            
            corrected_words.append(corrected_word)
        
        corrected = ' '.join(corrected_words)
        
        # Calculate confidence based on corrections made
        if corrections:
            confidence = 0.6  # Logic-based corrections have lower confidence
        else:
            confidence = 0.3  # No corrections, low confidence
        
        return {
            'corrected_text': corrected,
            'corrections_made': corrections,
            'confidence': confidence
        }
    
    def _get_corrections(self, original: str, corrected: str) -> list:
        """
        Compare original and corrected text to find what changed
        
        Args:
            original: Original text
            corrected: Corrected text
        
        Returns:
            List of corrections made
        """
        if original == corrected:
            return []
        
        original_words = original.split()
        corrected_words = corrected.split()
        
        corrections = []
        
        for i, (orig, corr) in enumerate(zip(original_words, corrected_words)):
            if orig != corr:
                corrections.append(f"{orig} → {corr}")
        
        # Handle length differences
        if len(corrected_words) != len(original_words):
            corrections.append(f"Length changed: {len(original_words)} → {len(corrected_words)} words")
        
        return corrections if corrections else ["Text reformatted"]
    
    def _update_stats(self, response_time_ms: float):
        """Update internal statistics"""
        self.stats['total_corrections'] += 1
        self.stats['total_response_time'] += response_time_ms
        self.stats['avg_response_time_ms'] = (
            self.stats['total_response_time'] / self.stats['total_corrections']
        )
    
    def get_stats(self) -> Dict:
        """
        Get correction statistics
        
        Returns:
            Dict with usage statistics
        """
        return {
            **self.stats,
            'groq_success_rate': (
                self.stats['groq_success'] / max(1, self.stats['total_corrections']) * 100
            ),
            'fallback_rate': (
                self.stats['fallback_used'] / max(1, self.stats['total_corrections']) * 100
            )
        }
    
    def add_to_dictionary(self, wrong: str, correct: str, language: str = 'en'):
        """
        Add custom spelling correction to dictionary
        
        Args:
            wrong: Misspelled word
            correct: Correct spelling
            language: 'en' for English, 'ar' for Arabic
        """
        if language == 'en':
            self.spelling_dict_en[wrong.lower()] = correct
        elif language == 'ar':
            self.spelling_dict_ar[wrong] = correct
        else:
            raise ValueError("Language must be 'en' or 'ar'")


# Convenience function for quick usage
def correct_spelling(text: str, enable_model: bool = True) -> str:
    """
    Quick spelling correction function
    
    Args:
        text: Text to correct
        enable_model: Use Groq model (True) or logic only (False)
    
    Returns:
        Corrected text
    """
    corrector = SpellingCorrector()
    result = corrector.correct(text, enable_model=enable_model)
    return result['corrected_text']


if __name__ == "__main__":
    # Test the spelling corrector
    print("="*80)
    print("SPELLING CORRECTION MODULE TEST")
    print("="*80)
    print()
    
    corrector = SpellingCorrector()
    
    test_samples = [
        "i payed for resturant food yesterday",
        "uber ride to airprot",
        "electrisity bill paymant",
        "دفعت فلوس في مطعم ماكدونالز",
        "اشتريت لابتوب من امازون",
        "دفعت في resturant حوالي ١٥٠ جنيه",
        "اشتريت grocerys من carrefour",
    ]
    
    for i, text in enumerate(test_samples, 1):
        print(f"Test {i}: {text}")
        
        # Test with Groq model
        result = corrector.correct(text, enable_model=True)
        print(f"  Method: {result['method_used']}")
        print(f"  Corrected: {result['corrected_text']}")
        print(f"  Confidence: {result['confidence']:.2f}")
        print(f"  Time: {result['response_time_ms']:.2f} ms")
        if result['corrections_made']:
            print(f"  Changes: {', '.join(result['corrections_made'])}")
        if result['error']:
            print(f"  Error: {result['error']}")
        print()
    
    # Print statistics
    print("="*80)
    print("STATISTICS")
    print("="*80)
    stats = corrector.get_stats()
    print(f"Total corrections: {stats['total_corrections']}")
    print(f"Groq successes: {stats['groq_success']} ({stats['groq_success_rate']:.1f}%)")
    print(f"Groq failures: {stats['groq_failures']}")
    print(f"Fallback used: {stats['fallback_used']} ({stats['fallback_rate']:.1f}%)")
    print(f"Average response time: {stats['avg_response_time_ms']:.2f} ms")
    print("="*80)
