"""
The full path from a user's sentence to a category.

    text -> spelling (our lists, then Qwen) -> normalise -> detect language -> universal model
                                                                              |
                                             sure (70% or more) --> answer <--+--> not sure
                                                                                     |
                                                        LLM fallback (Groq) <--------+
                                                                |
                                       not available: Arabic, English or mixed model

If the sentence does not say what the money was for, there is no category (None).
The result then has a message that asks the user for more details.
"""

import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from src.classifiers import LanguageRouter, TextClassifier
from src.llm import LLMFallback, WordChecker
from src.spelling import correct_spelling, replace_words, unknown_words
from src.text import MAX_LENGTH, clean, detect_language, normalize, split_expenses, telling_words

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"
MODEL_DIR = MODELS_DIR / "universal_final"

# On new handwritten sentences the model is right 99% of the time above this value,
# and 8 of its 10 mistakes are below it (see tests/evaluate_stability.py).
SURE = 0.70

# One request asks the LLMs for 10 expenses at most, so it cannot use up the daily Groq quota.
MAX_LLM_EXPENSES = 10

ASK_FOR_DETAILS = {
    "english": "We could not tell what this expense was for. Please add more details, "
               "such as the item, shop or service. Example: \"Paid 200 for the electricity bill\".",
    "arabic": "لم نتمكن من تحديد نوع هذا المصروف. من فضلك أضف تفاصيل أكثر، "
              "مثل اسم السلعة أو المتجر أو الخدمة. مثال: «دفعت 200 جنيه لفاتورة الكهرباء».",
}


class ExpenseClassifierPipeline:
    def __init__(self, groq_api_key: Optional[str] = None, model_dir: Path = MODEL_DIR):
        model_dir = Path(model_dir)
        self.model = TextClassifier(
            model_dir / "model.pkl", model_dir / "vectorizer.pkl", model_dir / "label_encoder.pkl")
        self.known_words = self.model.vectorizer.transformer_list[0][1].vocabulary_  # seen in training
        self.router = LanguageRouter(MODELS_DIR)
        self.llm = LLMFallback(groq_api_key, self.model.categories)
        self.word_checker = WordChecker(groq_api_key)

    def predict(self, text: str, use_llm: bool = False, voice: bool = False) -> Dict:
        """
        Classify one expense.

        use_llm allows both LLMs: Qwen for the spelling, and the fallback. voice means that the text comes from
        speech recognition, so Qwen also looks for misheard words. `llm_status` in the result says what happened:
        not_needed (our model was sure), confirmed, corrected (the LLM chose another
        category), unclear (the sentence does not say what the money was for), unavailable or disabled.

        If the sentence is not clear enough, `category` is None and `message` asks for more details.
        """
        start = time.perf_counter()
        original = clean(text)
        if not original:
            raise ValueError("Text is empty")
        if len(original) > MAX_LENGTH:
            raise ValueError(f"Text too long (max {MAX_LENGTH} characters)")

        corrected, corrections, spelling_source = self.correct(original, use_llm and bool(telling_words(original)), voice)
        language = detect_language(corrected)
        model_text = normalize(corrected)
        prediction = self.model.predict(model_text)

        category, llm_status, routed = prediction["category"], "not_needed", False
        words = telling_words(corrected)
        if not words:  # the model can be very sure about such words, and wrong
            category, llm_status = None, "unclear"
        elif prediction["confidence"] < SURE:
            answer = self.llm.ask(corrected) if use_llm else None
            if answer and answer["category"]:
                llm_status = "confirmed" if answer["category"] == category else "corrected"
                category, corrected = answer["category"], answer["corrected_text"]
            elif answer:
                category, llm_status = None, "unclear"
            else:
                llm_status = "unavailable" if use_llm else "disabled"
                if not any(word in self.known_words for word in words):  # "asdfgh": only a guess
                    category = None
                elif second := self.router.second_opinion(language, model_text, prediction):
                    category, routed = second["category"], True

        message = None
        if category is None:
            message = ASK_FOR_DETAILS["arabic" if language in ("arabic", "code-switched") else "english"]

        return {
            "category": category,
            "message": message,
            "confidence": round(prediction["confidence"], 4),
            "model_category": prediction["category"],
            "llm_status": llm_status,
            "routed": routed,
            "language": language,
            "original_text": original,
            "corrected_text": corrected,
            "corrections_made": corrections,
            "spelling_source": spelling_source,
            "top_3_predictions": prediction["top_3"],
            "processing_time_ms": round((time.perf_counter() - start) * 1000, 2),
        }

    def correct(self, text: str, use_llm: bool, voice: bool = False) -> Tuple[str, List[str], str]:
        """Return the corrected text, the changes, and who made them: "none", "local" or "llm"."""
        corrected, changes = correct_spelling(text)
        # The microphone writes real words, only the wrong ones. So does a typo, sometimes: then the model is unsure.
        if use_llm and (voice or self.model.predict(normalize(corrected))["confidence"] < SURE):
            corrected, more = self.word_checker.fix_sentence(corrected)
            return corrected, changes + more, "llm" if more else "local" if changes else "none"
        unknown = unknown_words(corrected, self.known_words)
        fixes = self.word_checker.fixes(corrected, unknown) if use_llm and unknown else {}
        if fixes:
            corrected, more = replace_words(corrected, fixes)
            return corrected, changes + more, "llm"
        return corrected, changes, "local" if changes else "none"

    def predict_multi(self, text: str, use_llm: bool = False, voice: bool = False) -> List[Dict]:
        """
        Find every expense in a sentence: "coffee and uber and electricity bill" gives three.

        A part counts as an expense of its own only if we trust its category and it differs from
        the one before it. Anything else ("fruits and vegetables", "then went home") stays with its neighbour.
        """
        text = clean(text)
        parts = split_expenses(text)
        ask = use_llm and len(parts) <= MAX_LLM_EXPENSES
        if len(parts) > 1:
            # Together, so several LLM answers take as long as one
            with ThreadPoolExecutor(max_workers=5) as pool:
                answers = list(pool.map(lambda part: self.predict(part, ask, voice), parts))
            found, start, end = [], 0, 0
            for part, answer in zip(parts, answers):
                at = text.index(part, end)
                end = at + len(part)
                trusted = answer["category"] and (
                    answer["confidence"] >= SURE or answer["llm_status"] in ("confirmed", "corrected"))
                if trusted and (not found or answer["category"] != found[-1]["category"]):
                    start = at if found else 0
                    found.append(answer)
                if found and text[start:end] != found[-1]["original_text"]:
                    corrected, corrections, source = self.correct(text[start:end], ask, voice)
                    found[-1].update(original_text=text[start:end], corrected_text=corrected,
                                     corrections_made=corrections, spelling_source=source)
            if len(found) > 1:
                return found
        return [self.predict(text, use_llm, voice)]
