"""
Make src/real_words.txt: correct English words and brands that the spelling step must not change.

  pip install pyspellchecker
  python -m scripts.make_real_words
"""
import joblib
from spellchecker import SpellChecker

from src.pipeline import MODEL_DIR
from src.spelling import HERE


def main():
    english = set(SpellChecker(language="en").word_frequency.words())
    brands = set(joblib.load(MODEL_DIR / "vectorizer.pkl").transformer_list[0][1].vocabulary_)  # seen in training
    words = sorted(w for w in english | brands if w.isascii() and w.isalpha() and len(w) > 2)
    (HERE / "real_words.txt").write_text("\n".join(words) + "\n", encoding="utf-8")
    print(f"{len(words)} words saved")


if __name__ == "__main__":
    main()
