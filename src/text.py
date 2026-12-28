"""Text handling: language detection, normalisation and splitting of several expenses."""

import re
from typing import List

MAX_LENGTH = 500


def detect_language(text: str) -> str:
    """Return "arabic", "english", "code-switched" or "unknown"."""
    arabic = sum("\u0600" <= c <= "\u06FF" for c in text)
    english = sum(c.isalpha() and c.isascii() for c in text)
    if arabic + english == 0:
        return "unknown"
    ratio = arabic / (arabic + english)
    if ratio > 0.8:
        return "arabic"
    if ratio < 0.2:
        return "english"
    return "code-switched"


def clean(text: str) -> str:
    """Remove extra spaces and repeated punctuation. The user still recognises the text."""
    return re.sub(r"[!?]{2,}", "!", " ".join(text.split())).strip()


def normalize(text: str) -> str:
    """
    Prepare text for the model. Training and prediction both use this function,
    so they cannot drift apart. The Flutter app has a copy (expense_classifier.dart).
    """
    text = clean(text).lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"[ؤئ]", "ء", text)
    text = re.sub(r"[\u064B-\u065F]", "", text)  # diacritics
    text = text.replace("ة", "ه")
    text = re.sub(r"\d+", " NUM ", text)
    return " ".join(text.split())


# Words that do not say what the money was for, as normalize() writes them.
_VAGUE_WORDS = frozenset("""
    num i we my me it this that a an the some for on to in at of from with and just only now again
    paid pay payed spent spend bought buy purchased purchase money amount lot lots much
    something anything thing things stuff item items expense expenses transaction
    today yesterday tonight egp usd sar aed le pound pounds dollar dollars euro euros
    test testing hello hi hey
    انا في من علي ل ب ده دي دفعت ادفع صرفت اشتريت شريت جبت فلوس مبلغ حاجه حاجات شي شيء اشياء
    كتير كثير شويه بعض النهارده انهارده اليوم امبارح امس
    جنيه جنيهات ريال درهم دينار دولار ليره يورو مرحبا اهلا تجربه
""".split())


def telling_words(text: str) -> List[str]:
    """The words that can say what the money was for. None in "paid 200", "اشتريت حاجة" or "???"."""
    return [word for word in re.findall(r"[^\W\d_]+", normalize(text).lower()) if word not in _VAGUE_WORDS]


# Words and marks that start a new expense. A comma inside a number (1,000) does not.
_CONJUNCTIONS = r"and|then|also|plus|كمان|وكمان|بعدها|وبعدها|بعدين|وبعدين|ثم|كذلك|أيضا"
_SEPARATOR = re.compile(rf"\b(?:{_CONJUNCTIONS})\b|[,،;](?!\d)", re.IGNORECASE)

# Arabic "and" is the letter و, alone or joined to the next word (وركبت).
# These words only begin with the same letter, so they are never cut.
_WAW_WORDS = (r"(?:وجب|وقود|وقت|ورد|ورق|ورش|وصف|وزار|وزن|واحد|وحد|وسط|وساد|وكال|وثيق|وديع|وظيف|واتس|ولاد|ولاع|ولد)\w*"
              r"|(?:وصل|وصلت|وصلة|واي|ورا|وراء|ولا|والد|والدي|والدة|والدتي|والدته|والدتها|وين|ويك)\b")
_WAW = re.compile(rf"(?:^|(?<=\s))(?!{_WAW_WORDS})و\s*(?=[\u0600-\u06FF]|\w)")


def split_expenses(text: str) -> List[str]:
    """
    Split a sentence where a new expense may start.

    "bought coffee and paid uber, electricity bill" -> ["bought coffee", "paid uber", "electricity bill"]
    "اشتريت من ستاربكس وركبت أوبر" -> ["اشتريت من ستاربكس", "ركبت أوبر"]

    A part is not always an expense ("fruits and vegetables"): predict_multi in pipeline.py decides.
    """
    parts = [part for piece in _SEPARATOR.split(text) for part in _WAW.split(piece)]
    parts = [part.strip(" .") for part in parts]
    return [part for part in parts if len(part) > 2] or [text.strip()]
