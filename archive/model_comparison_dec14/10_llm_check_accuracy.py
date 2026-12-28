"""
Does the LLM check really help?  Uses your real GROQ_API_KEY from .env.

Runs the 100 handwritten sentences with and without the LLM and counts the
answers it fixed and the answers it broke. Takes about 7 minutes, because it
waits between calls to stay inside the Groq free limits.

Usage: python tests/10_llm_check_accuracy.py [how_many]
"""
import csv
import os
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")
from api.config import settings  # noqa: E402
from src.pipeline import ExpenseClassifierPipeline  # noqa: E402

pipeline = ExpenseClassifierPipeline({
    "model_path": str(settings.MODEL_PATH),
    "vectorizer_path": str(settings.VECTORIZER_PATH),
    "label_encoder_path": str(settings.LABEL_ENCODER_PATH),
    "enable_spelling_correction": True,
    "groq_api_key": settings.GROQ_API_KEY,
})
if not pipeline.spelling_corrector.enable_ai:
    sys.exit("No working GROQ_API_KEY in .env")

with open(ROOT / "tests" / "fresh_queries.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
random.Random(42).shuffle(rows)  # so a short run still covers every category
rows = rows[:int(sys.argv[1]) if len(sys.argv) > 1 else len(rows)]

pause = float(os.getenv("PAUSE", "4"))
alone = checked = fixed = broke = unavailable = 0
times = []
for i, row in enumerate(rows):
    before = pipeline.predict(row["text"])["data"]["category"] == row["category"]
    data = pipeline.predict(row["text"], enable_spelling=True)["data"]
    after = data["category"] == row["category"]
    alone += before
    checked += after
    fixed += after and not before
    broke += before and not after
    if data["validation_status"] == "unavailable":
        unavailable += 1
    else:
        times.append(data["processing_time_ms"])
    if before != after:
        print(f"{'FIXED' if after else 'BROKE'}  {row['text']}  ->  {data['category']}  (right answer: {row['category']})")
    if i + 1 < len(rows):
        time.sleep(pause)

n = len(rows)
print(f"\nLLM model         : {pipeline.spelling_corrector.model_name}")
print(f"Our model alone   : {alone}/{n}")
print(f"With the LLM check: {checked}/{n}   (fixed {fixed}, broke {broke})")
print(f"LLM not available : {unavailable}/{n}")
if times:
    print(f"Typical time      : {sorted(times)[len(times) // 2]:.0f} ms")
