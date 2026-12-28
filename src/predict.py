"""
Simple prediction function.

    from src.predict import predict
    predict("Starbucks coffee")     # {"category": "Food & Dining", "confidence": ...}
    predict("paid 200")             # {"category": None, "message": "... Please add more details ..."}

Command line: python -m src.predict "دفعت فاتورة الكهرباء"
"""

import sys
from functools import lru_cache
from typing import Dict

from src.pipeline import ExpenseClassifierPipeline


@lru_cache(maxsize=1)
def _pipeline() -> ExpenseClassifierPipeline:
    return ExpenseClassifierPipeline()


def predict(text: str) -> Dict:
    """Return the category of one transaction, offline. If it is not clear, `message` asks for more details."""
    result = _pipeline().predict(text)
    return {"category": result["category"], "message": result["message"], "confidence": result["confidence"],
            "top_3": result["top_3_predictions"]}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(predict(" ".join(sys.argv[1:]) or "Starbucks coffee"))
