"""Counts the calls to the Groq LLMs, per day and per model.

The counts live in memory, so they restart with the server. Each call is also printed as one
"LLM_CALL" line, so the server logs keep the history.
"""

import json
import threading
from datetime import datetime, timezone

DAYS_KEPT = 7

_lock = threading.Lock()
_days: dict = {}  # "2026-12-20" -> model -> counts


def _number(headers, name):
    try:
        return int(float(headers.get(name)))
    except (AttributeError, TypeError, ValueError):
        return None


def record(model: str, headers=None, tokens: int = 0, error: str = None) -> None:
    """One call: its answer's rate-limit headers, its tokens, or the error that stopped it."""
    now = datetime.now(timezone.utc)
    left = {"requests_left_today": _number(headers, "x-ratelimit-remaining-requests"),
            "tokens_left_this_minute": _number(headers, "x-ratelimit-remaining-tokens")}
    with _lock:
        day = _days.setdefault(now.date().isoformat(), {})
        counts = day.setdefault(model, {"calls": 0, "answered": 0, "rate_limited": 0, "failed": 0, "tokens": 0})
        counts["calls"] += 1
        counts["tokens"] += tokens
        if error is None:
            counts["answered"] += 1
        elif error == "RateLimitError":
            counts["rate_limited"] += 1
        else:
            counts["failed"] += 1
        counts.update({k: v for k, v in left.items() if v is not None})
        for old in sorted(_days)[:-DAYS_KEPT]:
            del _days[old]
    print("LLM_CALL " + json.dumps({"time": now.isoformat(timespec="seconds"), "model": model,
                                     "tokens": tokens, "error": error, **left}), flush=True)


def report() -> dict:
    with _lock:
        return json.loads(json.dumps(_days))  # a copy


def create(client, **request):
    """client.chat.completions.create, counted."""
    model = request["model"]
    try:
        raw = client.chat.completions.with_raw_response.create(**request)
    except Exception as error:
        record(model, getattr(getattr(error, "response", None), "headers", None), error=type(error).__name__)
        raise
    response = raw.parse()
    record(model, raw.headers, tokens=getattr(response.usage, "total_tokens", 0) or 0)
    return response
