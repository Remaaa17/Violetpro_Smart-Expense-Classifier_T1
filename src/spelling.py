"""
Local spelling correction: instant, free and works offline.

1. CORRECTIONS: mistakes we know, in both languages.
2. Other English words: if a word is one or two letters away from an expense word, use that word.
   expense_words.txt holds the words we can correct to. real_words.txt holds correct English words,
   which are never changed ("medicate" is not "medicine"). scripts/make_real_words.py makes it.
Words that are still unknown can go to an LLM: see WordChecker in llm.py.
"""

import re
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from src.text import normalize

HERE = Path(__file__).resolve().parent

CORRECTIONS = {
    # Payments and places
    "payed": "paid", "payd": "paid", "recieve": "receive", "recieved": "received",
    "tranferred": "transferred", "paymant": "payment", "bil": "bill",
    "resturant": "restaurant", "restaurent": "restaurant", "restuarant": "restaurant",
    "resteraunt": "restaurant", "airprot": "airport", "ariport": "airport",
    "markt": "market", "staion": "station", "goverment": "government",
    # Things people buy
    "coffe": "coffee", "coffie": "coffee", "croisant": "croissant",
    "grocerys": "groceries", "grocries": "groceries", "grocerries": "groceries",
    "electrisity": "electricity", "electricty": "electricity", "electrcity": "electricity",
    "gasolin": "gasoline", "tiket": "ticket", "tickt": "ticket",
    "subscriptin": "subscription", "subscrption": "subscription",
    "docter": "doctor", "dentst": "dentist", "phne": "phone",
    # Brands
    "mcdonalds": "mcdonald's", "carefour": "carrefour", "starbcks": "starbucks", "amazone": "amazon",
    # Arabic
    "دفعتت": "دفعت", "اشتريتت": "اشتريت", "صرفتت": "صرفت", "ملأتت": "ملأت",
    "ماكدونالز": "ماكدونالدز", "سترباكس": "ستاربكس", "فتوره": "فاتورة",
}


def _read(name: str) -> frozenset:
    path = HERE / name
    return frozenset(path.read_text(encoding="utf-8").split()) if path.exists() else frozenset()


EXPENSE_WORDS = _read("expense_words.txt")
REAL_WORDS = _read("real_words.txt")


def _distance(a: str, b: str) -> int:
    """Letters to add, remove, change or swap to turn a into b."""
    before, row = [], list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        before, last, row = row, before, [i]
        for j, y in enumerate(b, 1):
            cost = min(before[j] + 1, row[j - 1] + 1, before[j - 1] + (x != y))
            if i > 1 and j > 1 and x == b[j - 2] and a[i - 2] == y:
                cost = min(cost, last[j - 2] + 1)
            row.append(cost)
    return row[-1]


@lru_cache(maxsize=10_000)
def closest_expense_word(word: str) -> Optional[str]:
    """The expense word this typo stands for, or None if nothing is close enough."""
    if len(word) < 5 or word in EXPENSE_WORDS:
        return None
    allowed = 1 if len(word) < 8 else 2
    near = [(_distance(word, right), right) for right in EXPENSE_WORDS
            if right[0] == word[0] and abs(len(right) - len(word)) <= allowed]
    best = min(near, default=(allowed + 1, ""))
    return best[1] if best[0] <= allowed else None


def correct_spelling(text: str, guess: bool = True) -> Tuple[str, List[str]]:
    """Return the corrected text and a list such as ["payed → paid"].

    guess=False uses the CORRECTIONS list only, like the phone app.
    """
    changes = []

    def fix(match):
        word = match.group()
        lower = word.lower()
        right = CORRECTIONS.get(lower)
        if right is None and guess and lower.isascii() and lower.isalpha() and lower not in REAL_WORDS:
            right = closest_expense_word(lower)
        if right is None:
            return word
        changes.append(f"{word} → {right}")
        return right

    return re.sub(r"\w+", fix, text), changes


def unknown_words(text: str, vocabulary) -> List[str]:
    """Words that are in none of our lists and that our model never saw in training."""
    def known(word):
        plain = normalize(word)
        # Arabic joins "and", "the", "for" and "with" to the next word
        bare = re.sub(r"^و?(?:ال|لل|بال|ب|ل)?", "", plain)
        return any(w in vocabulary or w in REAL_WORDS or w in EXPENSE_WORDS for w in (plain, bare, plain[1:] if plain[0] == "و" else plain))

    return [word for word in dict.fromkeys(re.findall(r"[^\W\d_]{4,}", text)) if not known(word)]


def replace_words(text: str, fixes: Dict[str, str]) -> Tuple[str, List[str]]:
    changes = [f"{wrong} → {right}" for wrong, right in fixes.items()]
    return re.sub(r"\w+", lambda m: fixes.get(m.group(), m.group()), text), changes
