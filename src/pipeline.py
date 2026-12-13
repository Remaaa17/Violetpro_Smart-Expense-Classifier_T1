"""
Complete Production Pipeline for Smart Expense Classifier

This module implements the full end-to-end pipeline from user query to prediction:
1. Input Validation & Language Detection
2. Spelling Correction (Two-Layer: AI + Dictionary Fallback)
3. Text Preprocessing & Normalization
4. Feature Extraction (TF-IDF)
5. Model Inference
6. Result Formatting

Usage:
    from src.pipeline import ExpenseClassifierPipeline
    
    pipeline = ExpenseClassifierPipeline(config={
        'model_path': 'models/validation_models/logistic_regression.pkl',
        'vectorizer_path': 'models/validation_models/tfidf_vectorizer.pkl',
        'label_encoder_path': 'models/validation_models/label_encoder.pkl'
    })
    
    result = pipeline.predict("دفعت فلوس في McDonald's", enable_spelling=True)
    print(result['data']['category'])  # "Food & Dining"
"""

import os
import re
import time
import joblib
import numpy as np
from typing import Dict, List, Optional, Tuple
from groq import Groq


# ============================================================================
# Layer 0: Multi-Expense Splitter
# ============================================================================

# Conjunctions that signal a new expense in the same sentence
_SPLIT_PATTERN = re.compile(
    r'(?<!\w)'                        # not inside a word
    r'(?:'
    r'\band\b'                        # English: and
    r'|\bthen\b'                      # English: then
    r'|\balso\b'                      # English: also
    r'|\bplus\b'                      # English: plus
    r'|\bكمان\b'                      # Arabic: also
    r'|\bوكمان\b'                     # Arabic: also
    r'|\bبعدها\b'                     # Arabic: after that
    r'|\bوبعدين\b'                    # Arabic: and then
    r'|\bثم\b'                        # Arabic: then
    r'|\bكذلك\b'                      # Arabic: also
    r'|\bأيضا\b'                      # Arabic: also
    r'|،'                             # Arabic comma
    r'|,'                             # Latin comma
    r'|;'                             # semicolon
    r')'
    r'(?!\w)',
    re.IGNORECASE | re.UNICODE
)

# Arabic standalone و only when surrounded by spaces (not part of a word)
_WAW_PATTERN = re.compile(r'(?<!\S)و(?!\S)', re.UNICODE)

# Arabic attached و at start of a verb/noun — split before it
# matches و followed immediately by Arabic letters (وركبت، ودفعت، واشتريت)
_WAW_ATTACHED = re.compile(r'(?<=\s)و(?=[\u0600-\u06FF])', re.UNICODE)


def split_expenses(text: str) -> List[str]:
    """
    Split a multi-expense query into individual expense mentions.

    Examples
    --------
    "bought coffee and paid uber and electricity bill"
    → ["bought coffee", "paid uber", "electricity bill"]

    "اشتريت من ستاربكس وركبت أوبر ودفعت فاتورة النت"
    → ["اشتريت من ستاربكس", "ركبت أوبر", "دفعت فاتورة النت"]

    "دفعت KFC وبعدين ركبت Uber, then paid electricity"
    → ["دفعت KFC", "ركبت Uber", "paid electricity"]

    Args:
        text: Raw user input (single or multi-expense)

    Returns:
        List of individual expense strings.
        Returns [text] (list of one) if only one expense is detected.
    """
    if not text or not text.strip():
        return []

    # First pass: split on explicit conjunctions and punctuation
    parts = _SPLIT_PATTERN.split(text)

    # Second pass: split remaining parts on standalone Arabic و
    # and on attached و (وركبت، ودفعت) — split BEFORE the verb
    final_parts = []
    for part in parts:
        # standalone و
        sub = _WAW_PATTERN.split(part)
        # attached و — insert space before it then split
        expanded = []
        for s in sub:
            # replace attached و with separator then split
            s2 = _WAW_ATTACHED.sub('|||و', s)
            expanded.extend(s2.split('|||'))
        final_parts.extend(expanded)

    # Clean and filter — also strip leading conjunction leftovers (و، and, then, also)
    _leading = re.compile(
        r'^(?:and|then|also|plus|و|ثم|كمان|بعدها|وبعدين|وكمان|كذلك|أيضا)\s*',
        re.IGNORECASE | re.UNICODE
    )
    cleaned = []
    for p in final_parts:
        p = _leading.sub('', p.strip()).strip()
        if p and len(p) > 2:
            cleaned.append(p)

    return cleaned if cleaned else [text.strip()]


# ============================================================================
# Layer 1: Input Validation & Language Detection
# ============================================================================

class InputValidator:
    """Validates user input and detects language type"""
    
    def validate(self, text: str) -> Dict:
        """
        Validate user input
        
        Args:
            text: User input text
            
        Returns:
            {
                "valid": bool,
                "text": str,
                "language": str,  # "arabic", "english", "code-switched"
                "errors": list
            }
        """
        errors = []
        
        # Check if empty
        if not text or not text.strip():
            errors.append("Text is empty")
            return {
                "valid": False,
                "text": "",
                "language": "unknown",
                "errors": errors
            }
        
        # Check length
        if len(text) > 500:
            errors.append("Text too long (max 500 characters)")
        
        # Detect language
        language = self._detect_language(text)
        
        # Clean text
        cleaned_text = self._clean_text(text)
        
        return {
            "valid": len(errors) == 0,
            "text": cleaned_text,
            "language": language,
            "errors": errors
        }
    
    def _detect_language(self, text: str) -> str:
        """
        Detect if text is Arabic, English, or Code-Switched
        
        Args:
            text: Input text
            
        Returns:
            "arabic", "english", "code-switched", or "unknown"
        """
        # Count Arabic characters (Unicode range U+0600 to U+06FF)
        arabic_chars = sum(1 for c in text if '\u0600' <= c <= '\u06FF')
        
        # Count English letters
        english_chars = sum(1 for c in text if c.isalpha() and c.isascii())
        
        total_chars = arabic_chars + english_chars
        
        if total_chars == 0:
            return "unknown"
        
        arabic_ratio = arabic_chars / total_chars
        
        if arabic_ratio > 0.8:
            return "arabic"
        elif arabic_ratio < 0.2:
            return "english"
        else:
            return "code-switched"
    
    def _clean_text(self, text: str) -> str:
        """
        Remove unwanted characters while preserving meaning
        
        Args:
            text: Input text
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = " ".join(text.split())
        
        # Remove multiple punctuation
        text = re.sub(r'[!?]{2,}', '!', text)
        
        return text.strip()


# ============================================================================
# Layer 2: Spelling Correction (Two-Layer Fallback)
# ============================================================================

class SpellingCorrectionLayer:
    """
    Two-layer spelling correction system:
    - Layer 1: Groq AI Model (qwen-qwq-32b)
    - Layer 2: Dictionary Logic (always available as fallback)
    """
    
    def __init__(self, enable_ai: bool = True, groq_api_key: Optional[str] = None):
        """
        Initialize spelling correction layer
        
        Args:
            enable_ai: Whether to use AI correction (default: True)
            groq_api_key: Groq API key (if None, reads from env)
        """
        self.enable_ai = enable_ai
        
        if enable_ai:
            api_key = groq_api_key or os.getenv('GROQ_API_KEY')
            if api_key and api_key.startswith('gsk_'):
                try:
                    self.groq_client = Groq(api_key=api_key)
                except Exception as e:
                    print(f"Warning: Could not initialize Groq client: {e}. AI correction disabled.")
                    self.enable_ai = False
            else:
                print("Warning: GROQ_API_KEY not set or invalid. Spelling correction will use dictionary fallback only.")
                self.enable_ai = False
        
        self.dictionary = self._load_correction_dictionary()
    
    def correct(self, text: str, language: str) -> Dict:
        """
        Two-layer spelling correction
        
        Args:
            text: Input text
            language: Detected language type
            
        Returns:
            {
                "corrected_text": str,
                "corrections": list,
                "method": str,  # "ai", "dictionary", "none"
                "confidence": float,
                "time_ms": float
            }
        """
        start_time = time.time()
        
        # Layer 1: Try AI correction
        if self.enable_ai:
            try:
                result = self._ai_correction(text, language)
                result['time_ms'] = round((time.time() - start_time) * 1000, 2)
                return result
            except Exception as e:
                print(f"AI correction failed: {e}, falling back to dictionary")
        
        # Layer 2: Dictionary fallback
        result = self._dictionary_correction(text, language)
        result['time_ms'] = round((time.time() - start_time) * 1000, 2)
        return result
    
    def _ai_correction(self, text: str, language: str) -> Dict:
        """
        Groq AI-based spelling correction
        
        Args:
            text: Input text
            language: Detected language
            
        Returns:
            Correction result dict
        """
        prompt = self._build_prompt(text, language)
        
        response = self.groq_client.chat.completions.create(
            model="qwen-qwq-32b",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=100,
            timeout=1.0
        )
        
        corrected = response.choices[0].message.content.strip()
        
        # Find what was corrected
        corrections = self._find_differences(text, corrected)
        
        return {
            "corrected_text": corrected,
            "corrections": corrections,
            "method": "ai",
            "confidence": 0.9
        }
    
    def _dictionary_correction(self, text: str, language: str) -> Dict:
        """
        Fast dictionary-based spelling correction
        
        Args:
            text: Input text
            language: Detected language
            
        Returns:
            Correction result dict
        """
        words = text.split()
        corrected_words = []
        corrections = []
        
        for word in words:
            word_lower = word.lower()
            
            # Check dictionary
            if word_lower in self.dictionary:
                corrected = self.dictionary[word_lower]
                corrected_words.append(corrected)
                corrections.append(f"{word} → {corrected}")
            else:
                corrected_words.append(word)
        
        return {
            "corrected_text": " ".join(corrected_words),
            "corrections": corrections,
            "method": "dictionary" if corrections else "none",
            "confidence": 1.0 if corrections else 0.5
        }
    
    def _build_prompt(self, text: str, language: str) -> str:
        """Build prompt for AI spelling correction"""
        if language == "arabic":
            return f"صحح الأخطاء الإملائية في النص التالي، أعد النص فقط بدون أي شرح:\n{text}"
        elif language == "code-switched":
            return f"Fix spelling mistakes in this mixed Arabic-English text. Return only the corrected text without explanation:\n{text}"
        else:
            return f"Fix spelling mistakes in this text. Return only the corrected text without explanation:\n{text}"
    
    def _find_differences(self, original: str, corrected: str) -> List[str]:
        """Find words that were corrected"""
        orig_words = original.split()
        corr_words = corrected.split()
        
        corrections = []
        for i, (orig, corr) in enumerate(zip(orig_words, corr_words)):
            if orig != corr:
                corrections.append(f"{orig} → {corr}")
        
        return corrections
    
    def _load_correction_dictionary(self) -> Dict[str, str]:
        """
        Load common spelling corrections
        
        Returns:
            Dictionary mapping misspelled words to correct ones
        """
        return {
            # English common mistakes
            'resturant': 'restaurant',
            'restaurent': 'restaurant',
            'resteraunt': 'restaurant',
            'payed': 'paid',
            'recieve': 'receive',
            'occured': 'occurred',
            'seperate': 'separate',
            'goverment': 'government',
            'untill': 'until',
            'occassion': 'occasion',
            
            # Arabic common mistakes (transliterated)
            'مطعم': 'مطعم',
            'دفعت': 'دفعت',
            'اشتريت': 'اشتريت',
            
            # Mixed/code-switched
            'mcdonalds': "mcdonald's",
            'starbucks': 'starbucks',
            'uber': 'uber',
            'carrefour': 'carrefour',
            
            # Add more as needed
        }


# ============================================================================
# Layer 3: Text Preprocessing & Normalization
# ============================================================================

class TextPreprocessor:
    """Normalize and preprocess text for model input"""
    
    def preprocess(self, text: str, language: str) -> str:
        """
        Normalize text for model input
        
        Args:
            text: Input text
            language: Detected language
            
        Returns:
            Preprocessed text
        """
        # Lowercase (for English and mixed)
        if language in ["english", "code-switched"]:
            text = text.lower()
        
        # Arabic normalization
        if language in ["arabic", "code-switched"]:
            text = self._normalize_arabic(text)
        
        # Remove extra whitespace
        text = " ".join(text.split())
        
        # Handle special tokens
        text = self._handle_special_tokens(text)
        
        return text
    
    def _normalize_arabic(self, text: str) -> str:
        """
        Normalize Arabic characters
        
        Args:
            text: Text containing Arabic
            
        Returns:
            Normalized text
        """
        # Normalize Alef variants (إ أ آ → ا)
        text = re.sub(r'[إأآا]', 'ا', text)
        
        # Normalize Hamza (ؤ ئ → ء)
        text = re.sub(r'[ؤئ]', 'ء', text)
        
        # Remove diacritics (tashkeel)
        text = re.sub(r'[\u064B-\u065F]', '', text)
        
        # Normalize Taa Marbuta (ة → ه)
        text = re.sub(r'ة', 'ه', text)
        
        return text
    
    def _handle_special_tokens(self, text: str) -> str:
        """
        Handle numbers, URLs, etc.
        
        Args:
            text: Input text
            
        Returns:
            Text with special tokens handled
        """
        # Replace numbers with token
        text = re.sub(r'\d+', ' NUM ', text)
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+', '', text)
        
        # Remove extra whitespace after replacements
        text = " ".join(text.split())
        
        return text


# ============================================================================
# Layer 4: Feature Extraction (TF-IDF)
# ============================================================================

class FeatureExtractor:
    """Extract TF-IDF features from text"""
    
    def __init__(self, vectorizer_path: str):
        """
        Initialize feature extractor
        
        Args:
            vectorizer_path: Path to pre-trained TF-IDF vectorizer
        """
        self.vectorizer = joblib.load(vectorizer_path)
    
    def extract(self, text: str) -> np.ndarray:
        """
        Transform text to TF-IDF features
        
        Args:
            text: Preprocessed text
            
        Returns:
            Sparse feature matrix of shape (1, n_features)
        """
        features = self.vectorizer.transform([text])
        return features


# ============================================================================
# Layer 5: Model Inference
# ============================================================================

class ModelInference:
    """Make predictions using trained model"""
    
    def __init__(self, model_path: str, label_encoder_path: str):
        """
        Initialize model inference
        
        Args:
            model_path: Path to trained model
            label_encoder_path: Path to label encoder
        """
        self.model = joblib.load(model_path)
        self.label_encoder = joblib.load(label_encoder_path)
        self.categories = self.label_encoder.classes_
    
    def predict(self, features: np.ndarray) -> Dict:
        """
        Make prediction with confidence scores
        
        Args:
            features: TF-IDF feature matrix
            
        Returns:
            {
                "category": str,
                "confidence": float,
                "all_probabilities": dict,
                "top_3": list
            }
        """
        # Get probabilities
        if hasattr(self.model, 'predict_proba'):
            probabilities = self.model.predict_proba(features)[0]
        else:
            # For models without predict_proba (Linear SVM)
            decision = self.model.decision_function(features)[0]
            probabilities = self._softmax(decision)
        
        # Get top prediction
        top_idx = np.argmax(probabilities)
        category = self.categories[top_idx]
        confidence = float(probabilities[top_idx])
        
        # Get all probabilities
        all_probs = {
            self.categories[i]: float(probabilities[i])
            for i in range(len(self.categories))
        }
        
        # Get top 3 predictions
        top_3_idx = np.argsort(probabilities)[-3:][::-1]
        top_3 = [
            {
                "category": self.categories[i],
                "confidence": float(probabilities[i])
            }
            for i in top_3_idx
        ]
        
        return {
            "category": category,
            "confidence": confidence,
            "all_probabilities": all_probs,
            "top_3": top_3
        }
    
    def _softmax(self, x: np.ndarray) -> np.ndarray:
        """
        Convert decision function scores to probabilities
        
        Args:
            x: Decision function scores
            
        Returns:
            Probability distribution
        """
        exp_x = np.exp(x - np.max(x))
        return exp_x / exp_x.sum()


# ============================================================================
# Layer 5b: Language Router — routes low-confidence predictions to
#            language-specific models (matches architecture diagram)
# ============================================================================

class LanguageRouter:
    """
    When the universal model returns low confidence, route to a
    language-specific model for a second opinion.

    Arabic  → models/arabic_models/arabic_balanced_classifier.joblib
    English → models/validation_models/linear_svm.pkl
    Mixed   → models/complex_codeswitched_models/naive_bayes.pkl
    """

    # Confidence below this threshold triggers routing
    CONFIDENCE_THRESHOLD = 0.60

    def __init__(self, base_dir: str):
        base = os.path.abspath(base_dir)
        self._models: Dict[str, Optional[ModelInference]] = {
            "arabic"       : None,
            "english"      : None,
            "code-switched": None,
        }

        specs = {
            "arabic": (
                os.path.join(base, "models", "arabic_models", "arabic_balanced_classifier.joblib"),
                os.path.join(base, "models", "arabic_models", "arabic_balanced_vectorizer.joblib"),
                os.path.join(base, "models", "arabic_models", "arabic_balanced_metadata.json"),
            ),
            "english": (
                os.path.join(base, "models", "validation_models", "linear_svm.pkl"),
                os.path.join(base, "models", "validation_models", "tfidf_vectorizer.pkl"),
                os.path.join(base, "models", "validation_models", "label_encoder.pkl"),
            ),
            "code-switched": (
                os.path.join(base, "models", "complex_codeswitched_models", "naive_bayes.pkl"),
                os.path.join(base, "models", "complex_codeswitched_models", "tfidf_vectorizer.pkl"),
                os.path.join(base, "models", "complex_codeswitched_models", "label_encoder.pkl"),
            ),
        }

        for lang, (model_path, vec_path, enc_path) in specs.items():
            try:
                # Arabic balanced classifier is a sklearn Pipeline
                # (vectorizer built-in), so wrap accordingly
                if lang == "arabic":
                    if os.path.exists(model_path):
                        self._models[lang] = _PipelineModelInference(model_path)
                else:
                    if os.path.exists(model_path) and os.path.exists(vec_path) and os.path.exists(enc_path):
                        self._models[lang] = _VecModelInference(model_path, vec_path, enc_path)
            except Exception as e:
                print(f"LanguageRouter: could not load {lang} model — {e}")

    def route(self, language: str, processed_text: str,
              universal_prediction: Dict) -> Dict:
        """
        If universal confidence is high, return universal result unchanged.
        If low, run the language-specific model and return whichever is
        more confident.
        """
        confidence = universal_prediction["confidence"]
        if confidence >= self.CONFIDENCE_THRESHOLD:
            universal_prediction["routed"] = False
            universal_prediction["route_reason"] = "confident"
            return universal_prediction

        # Try language-specific model
        specific_model = self._models.get(language)
        if specific_model is None:
            universal_prediction["routed"] = False
            universal_prediction["route_reason"] = "no_specific_model"
            return universal_prediction

        try:
            specific_pred = specific_model.predict(processed_text)
            # Return whichever prediction is more confident
            if specific_pred["confidence"] >= confidence:
                specific_pred["routed"] = True
                specific_pred["route_reason"] = f"low_confidence_{confidence:.2f}_routed_to_{language}_model"
                specific_pred["universal_category"]   = universal_prediction["category"]
                specific_pred["universal_confidence"] = confidence
                return specific_pred
        except Exception:
            pass

        universal_prediction["routed"] = False
        universal_prediction["route_reason"] = f"specific_model_failed_kept_universal"
        return universal_prediction


class _PipelineModelInference:
    """Wraps a sklearn Pipeline that has the vectorizer built-in (arabic model)."""

    def __init__(self, model_path: str):
        self.model = joblib.load(model_path)
        import json
        meta_path = model_path.replace(".joblib", "_metadata.json")
        if os.path.exists(meta_path):
            with open(meta_path) as f:
                meta = json.load(f)
            self.categories = np.array(meta.get("categories", []))
        else:
            self.categories = np.array([])

    def predict(self, text: str) -> Dict:
        pred = self.model.predict([text])[0]
        if hasattr(self.model, "predict_proba"):
            proba = self.model.predict_proba([text])[0]
            conf  = float(np.max(proba))
            top3_idx = np.argsort(proba)[-3:][::-1]
            if len(self.categories):
                top3 = [{"category": str(self.categories[i]),
                          "confidence": float(proba[i])} for i in top3_idx]
                cat  = str(self.categories[np.argmax(proba)])
            else:
                top3 = [{"category": str(pred), "confidence": conf}]
                cat  = str(pred)
        else:
            conf = 0.75
            cat  = str(pred)
            top3 = [{"category": cat, "confidence": conf}]

        return {"category": cat, "confidence": conf,
                "top_3": top3, "all_probabilities": {}}


class _VecModelInference:
    """Wraps a separate vectorizer + model + label encoder (validation/cs models)."""

    def __init__(self, model_path: str, vec_path: str, enc_path: str):
        self.model      = joblib.load(model_path)
        self.vectorizer = joblib.load(vec_path)
        self.encoder    = joblib.load(enc_path)
        self.categories = self.encoder.classes_

    def predict(self, text: str) -> Dict:
        X    = self.vectorizer.transform([text])
        pred = self.model.predict(X)[0]
        if hasattr(self.model, "predict_proba"):
            proba    = self.model.predict_proba(X)[0]
            conf     = float(np.max(proba))
            top3_idx = np.argsort(proba)[-3:][::-1]
            top3     = [{"category": str(self.categories[i]),
                          "confidence": float(proba[i])} for i in top3_idx]
        else:
            conf  = 0.75
            top3  = []
        cat = str(self.encoder.inverse_transform([pred])[0])
        return {"category": cat, "confidence": conf,
                "top_3": top3, "all_probabilities": {}}


# ============================================================================
# Layer 6: Complete Pipeline
# ============================================================================

class ExpenseClassifierPipeline:
    """
    Complete end-to-end pipeline for expense classification
    
    Pipeline:
        User Query → Validation → Spelling Correction → Preprocessing 
        → Feature Extraction → Model Inference → Result
    """
    
    def __init__(self, config: Dict):
        """
        Initialize complete pipeline
        
        Args:
            config: Configuration dict with keys:
                - model_path: Path to trained model
                - vectorizer_path: Path to TF-IDF vectorizer
                - label_encoder_path: Path to label encoder
                - enable_spelling_correction: Whether to enable spelling correction (default: False)
                - groq_api_key: Groq API key (optional)
        """
        self.validator = InputValidator()
        
        self.spelling_corrector = SpellingCorrectionLayer(
            enable_ai=config.get('enable_spelling_correction', False),
            groq_api_key=config.get('groq_api_key')
        )
        
        self.preprocessor = TextPreprocessor()
        
        self.feature_extractor = FeatureExtractor(config['vectorizer_path'])

        self.model = ModelInference(
            config['model_path'],
            config['label_encoder_path']
        )

        # Language router — routes low-confidence predictions to specific models
        base_dir = config.get('base_dir',
                              str(os.path.dirname(os.path.dirname(
                                  os.path.abspath(__file__)))))
        self.router = LanguageRouter(base_dir)
    
    def predict(
        self,
        text: str,
        enable_spelling: bool = False
    ) -> Dict:
        """
        Complete prediction pipeline
        
        Args:
            text: User input query
            enable_spelling: Whether to use spelling correction
            
        Returns:
            {
                "success": bool,
                "data": {
                    "category": str,
                    "confidence": float,
                    "original_text": str,
                    "corrected_text": str,
                    "language": str,
                    "corrections_made": list,
                    "top_3_predictions": list,
                    "processing_time_ms": float,
                    "layer_times": dict
                },
                "error": str (if failed)
            }
        """
        start_time = time.time()
        layer_times = {}
        
        try:
            # Layer 1: Validate input
            t1 = time.time()
            validation = self.validator.validate(text)
            layer_times['validation'] = round((time.time() - t1) * 1000, 2)
            
            if not validation['valid']:
                return {
                    "success": False,
                    "error": ", ".join(validation['errors'])
                }
            
            original_text = validation['text']
            language = validation['language']
            
            # Layer 2: Spelling correction
            t2 = time.time()
            if enable_spelling:
                spelling_result = self.spelling_corrector.correct(
                    original_text,
                    language
                )
                corrected_text = spelling_result['corrected_text']
                corrections = spelling_result['corrections']
                spelling_method = spelling_result['method']
            else:
                corrected_text = original_text
                corrections = []
                spelling_method = "disabled"
            layer_times['spelling_correction'] = round((time.time() - t2) * 1000, 2)
            
            # Layer 3: Preprocess
            t3 = time.time()
            processed_text = self.preprocessor.preprocess(
                corrected_text,
                language
            )
            layer_times['preprocessing'] = round((time.time() - t3) * 1000, 2)
            
            # Layer 4: Extract features
            t4 = time.time()
            features = self.feature_extractor.extract(processed_text)
            layer_times['feature_extraction'] = round((time.time() - t4) * 1000, 2)
            
            # Layer 5: Universal model predict
            t5 = time.time()
            prediction = self.model.predict(features)
            layer_times['model_inference'] = round((time.time() - t5) * 1000, 2)

            # Layer 5b: Route by language if confidence is low
            t5b = time.time()
            prediction = self.router.route(language, processed_text, prediction)
            layer_times['language_routing'] = round((time.time() - t5b) * 1000, 2)

            # Calculate total processing time
            processing_time = (time.time() - start_time) * 1000

            return {
                "success": True,
                "data": {
                    "category"            : prediction['category'],
                    "confidence"          : round(prediction['confidence'], 4),
                    "original_text"       : original_text,
                    "corrected_text"      : corrected_text,
                    "language"            : language,
                    "corrections_made"    : corrections,
                    "spelling_method"     : spelling_method,
                    "top_3_predictions"   : prediction['top_3'],
                    "routed"              : prediction.get('routed', False),
                    "route_reason"        : prediction.get('route_reason', ''),
                    "processing_time_ms"  : round(processing_time, 2),
                    "layer_times"         : layer_times
                }
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"Pipeline error: {str(e)}"
            }
    
    def predict_multi(
        self,
        text: str,
        enable_spelling: bool = False
    ) -> Dict:
        """
        Handle a query that may contain multiple expenses.

        Splits the input on Arabic/English conjunctions and punctuation,
        then runs the full pipeline on each part independently.

        Single-expense input is handled identically to predict().

        Args:
            text: User input — may contain one or many expenses
            enable_spelling: Whether to use spelling correction per part

        Returns:
            {
                "success": bool,
                "is_multi": bool,          # True if more than one expense found
                "count": int,              # number of expenses detected
                "expenses": [              # one entry per expense
                    {
                        "index": int,
                        "original_fragment": str,
                        "category": str,
                        "confidence": float,
                        "language": str,
                        "top_3_predictions": list,
                        "processing_time_ms": float
                    },
                    ...
                ],
                "total_processing_time_ms": float,
                "error": str               # only present on failure
            }
        """
        start_time = time.time()

        if not text or not text.strip():
            return {"success": False, "error": "Empty input"}

        parts = split_expenses(text)
        is_multi = len(parts) > 1
        expenses = []

        for idx, part in enumerate(parts):
            result = self.predict(part, enable_spelling=enable_spelling)
            if result["success"]:
                d = result["data"]
                expenses.append({
                    "index"              : idx,
                    "original_fragment"  : part,
                    "category"           : d["category"],
                    "confidence"         : d["confidence"],
                    "language"           : d["language"],
                    "top_3_predictions"  : d["top_3_predictions"],
                    "processing_time_ms" : d["processing_time_ms"],
                })
            else:
                expenses.append({
                    "index"            : idx,
                    "original_fragment": part,
                    "error"            : result.get("error", "Unknown error"),
                })

        total_ms = round((time.time() - start_time) * 1000, 2)

        return {
            "success"                 : True,
            "is_multi"                : is_multi,
            "count"                   : len(parts),
            "expenses"                : expenses,
            "total_processing_time_ms": total_ms,
        }

    def predict_batch(
        self,
        texts: List[str],
        enable_spelling: bool = False
    ) -> Dict:
        """
        Batch prediction for multiple texts
        
        Args:
            texts: List of input texts
            enable_spelling: Whether to use spelling correction
            
        Returns:
            {
                "success": bool,
                "data": {
                    "results": list,
                    "total_processed": int,
                    "total_time_ms": float,
                    "avg_time_per_item_ms": float
                }
            }
        """
        start_time = time.time()
        results = []
        
        for text in texts:
            result = self.predict(text, enable_spelling)
            results.append(result)
        
        total_time = (time.time() - start_time) * 1000
        
        return {
            "success": True,
            "data": {
                "results": results,
                "total_processed": len(results),
                "total_time_ms": round(total_time, 2),
                "avg_time_per_item_ms": round(total_time / len(results), 2)
            }
        }


# ============================================================================
# Testing
# ============================================================================

if __name__ == "__main__":
    # Test the complete pipeline
    print("Testing Complete Pipeline\n" + "="*60)
    
    # Initialize pipeline
    config = {
        'model_path': 'models/validation_models/logistic_regression.pkl',
        'vectorizer_path': 'models/validation_models/tfidf_vectorizer.pkl',
        'label_encoder_path': 'models/validation_models/label_encoder.pkl',
        'enable_spelling_correction': True
    }
    
    pipeline = ExpenseClassifierPipeline(config)
    
    # Test cases
    test_cases = [
        "دفعت فلوس في McDonald's",  # Code-switched
        "paid for uber ride",  # English
        "اشتريت من كارفور",  # Arabic
        "electricity bill payment",  # English
        "دفعت resturant"  # Misspelled code-switched
    ]
    
    for i, text in enumerate(test_cases, 1):
        print(f"\nTest {i}: {text}")
        print("-" * 60)
        
        # Predict without spelling correction
        result = pipeline.predict(text, enable_spelling=False)
        
        if result['success']:
            data = result['data']
            print(f"Category: {data['category']}")
            print(f"Confidence: {data['confidence']:.2%}")
            print(f"Language: {data['language']}")
            print(f"Processing Time: {data['processing_time_ms']}ms")
            print(f"Layer Times: {data['layer_times']}")
        else:
            print(f"Error: {result['error']}")
    
    print("\n" + "="*60)
    print("Pipeline test complete!")
