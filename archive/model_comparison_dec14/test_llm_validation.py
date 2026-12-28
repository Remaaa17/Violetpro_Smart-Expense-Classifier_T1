"""Checks the LLM layer without calling Groq.  Run: python tests/test_llm_validation.py"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.pipeline import ExpenseClassifierPipeline  # noqa: E402

M = ROOT / "models" / "universal_final"
pipeline = ExpenseClassifierPipeline({
    "model_path": str(M / "model.pkl"),
    "vectorizer_path": str(M / "vectorizer.pkl"),
    "label_encoder_path": str(M / "label_encoder.pkl"),
    "enable_spelling_correction": False,
})


def run(text, reply, enable=True):
    """Predict with a fake Groq that answers `reply`, or fails if it is an exception."""
    def create(**kwargs):
        if isinstance(reply, Exception):
            raise reply
        content = reply if isinstance(reply, str) else json.dumps(reply, ensure_ascii=False)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

    layer = pipeline.spelling_corrector
    layer.enable_ai = True
    layer.groq_client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    return pipeline.predict(text, enable_spelling=enable)["data"]


TEXT = "paid electricity bill"
OURS = "Utilities & Services"

r = run(TEXT, {"corrected_text": TEXT, "category": OURS})
assert (r["category"], r["validation_status"]) == (OURS, "confirmed")

r = run(TEXT, {"corrected_text": TEXT, "category": "Income"})
assert (r["category"], r["model_category"], r["validation_status"]) == ("Income", OURS, "corrected")

# Bad LLM answers must never reach the user
for reply in ({"corrected_text": TEXT, "category": "Crypto"}, {"corrected_text": TEXT, "category": None},
              {"corrected_text": TEXT, "category": ["Income"]}, "not json", "[]", TimeoutError("slow")):
    r = run(TEXT, reply)
    assert (r["category"], r["validation_status"]) == (OURS, "unavailable"), reply

r = run("payed electrisity bil", {"corrected_text": "paid electricity bill", "category": OURS})
assert r["corrected_text"] == TEXT and r["spelling_method"] == "ai"

r = run(TEXT, {"corrected_text": "x" * 400, "category": OURS})
assert r["corrected_text"] == TEXT

r = run(TEXT, {"category": "Income"}, enable=False)
assert (r["category"], r["validation_status"]) == (OURS, "disabled")

print("LLM validation: all checks passed")
