"""
How many Groq calls does one request make? Counted offline with a fake Groq client, so no quota is used.

    python -m tests.measure_llm_calls

Runs every handwritten sentence (blind set included: only counted, never used for training) through
/predict/multi with use_llm on, typed and as voice, and prints the calls per 100 requests for each model.
Caches are cleared before each sentence, so this is the worst case for a server that sees new sentences.
"""

import json
from collections import Counter
from types import SimpleNamespace

from src import llm, usage
from src.pipeline import ExpenseClassifierPipeline
from tests.handwritten import load, load_all

calls = Counter()


class FakeGroq:
    """Answers like Groq: no spelling fixes, the sentence heard as written, and the model's own category."""

    def __init__(self, categories):
        self.category = categories[0]
        self.chat = SimpleNamespace(completions=SimpleNamespace(with_raw_response=self))

    def create(self, model, messages, **_):
        calls[model] += 1
        system, text = messages[0]["content"], messages[1]["content"]
        if system == llm.HEARD_PROMPT:
            answer = {"said": text}
        elif model == llm.SPELLING_MODEL:
            answer = {"fixes": {}}
        else:
            answer = {"category": self.category, "corrected_text": text}
        response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(answer)))],
                                   usage=SimpleNamespace(total_tokens=0))
        return SimpleNamespace(parse=lambda: response, headers={})


def main():
    usage.print = lambda *a, **k: None  # silence the LLM_CALL log lines
    pipeline = ExpenseClassifierPipeline()
    fake = FakeGroq(pipeline.model.categories)
    pipeline.llm.client = pipeline.word_checker.client = fake
    sentences = [text for text, _ in load_all() + load("blind")]

    rows = []
    for voice in (False, True):
        calls.clear()
        for text in sentences:
            pipeline.word_checker.seen.clear()
            pipeline.word_checker.heard.clear()
            pipeline.predict_multi(text, use_llm=True, voice=voice)
        rows.append(("voice" if voice else "typed", dict(calls)))

    print(f"{len(sentences)} sentences, /predict/multi with use_llm on. Calls per 100 requests:")
    for mode, counted in rows:
        spelling, fallback = counted.get(llm.SPELLING_MODEL, 0), counted.get(llm.DEFAULT_MODEL, 0)
        print(f"  {mode:5}  {llm.SPELLING_MODEL}: {100 * spelling / len(sentences):5.1f}   "
              f"{llm.DEFAULT_MODEL}: {100 * fallback / len(sentences):5.1f}")


if __name__ == "__main__":
    main()
