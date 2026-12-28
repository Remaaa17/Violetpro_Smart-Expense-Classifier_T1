"""
Does the LLM fallback really help?  Uses your real GROQ_API_KEY from .env.

Runs the handwritten sentences with and without the LLM and counts the answers it
fixed and the answers it broke. The LLM is called only when our model is not sure,
about 1 sentence in 4, so this takes about 4 minutes.

Usage: python -m tests.evaluate_llm
"""

import os
import sys
import time

from api.config import GROQ_API_KEY
from src.pipeline import ExpenseClassifierPipeline
from tests.handwritten import load_all


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pipeline = ExpenseClassifierPipeline(GROQ_API_KEY)
    if not pipeline.llm.available:
        sys.exit("No working GROQ_API_KEY in .env")

    pause = float(os.getenv("PAUSE", "4"))  # stay inside the Groq free limits
    cases = load_all()
    alone = final = fixed = broke = 0
    statuses, times = {}, []
    for text, category in cases:
        before = pipeline.predict(text)["category"] == category
        result = pipeline.predict(text, use_llm=True)
        after = result["category"] == category
        status = result["llm_status"]
        statuses[status] = statuses.get(status, 0) + 1
        alone, final = alone + before, final + after
        fixed, broke = fixed + (after and not before), broke + (before and not after)
        if before != after:
            print(f"{'FIXED' if after else 'BROKE'}  {text}  ->  {result['category']}  (right: {category})")
        if status != "not_needed":
            times.append(result["processing_time_ms"])
            time.sleep(pause)

    print(f"\nLLM               : {pipeline.llm.model}")
    print(f"Without the LLM   : {alone}/{len(cases)} = {alone / len(cases):.1%}")
    print(f"With the fallback : {final}/{len(cases)} = {final / len(cases):.1%}   (fixed {fixed}, broke {broke})")
    print(f"LLM status        : {statuses}")
    if times:
        print(f"Typical LLM time  : {sorted(times)[len(times) // 2]:.0f} ms")


if __name__ == "__main__":
    main()
