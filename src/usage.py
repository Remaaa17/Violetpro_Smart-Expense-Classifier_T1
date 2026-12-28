"""Counts the calls to the Groq LLMs, per day and per model, and stops them at a daily budget.

The counts live in memory, so they restart with the server. Each call is also printed as one
"LLM_CALL" line, so the server logs keep the history.

GROQ_DAILY_LIMIT (default 90, 0 = no limit) is the most calls per model per day (UTC). Groq's free
plan allows 100; the rest is left for tests. Past the budget, create() raises BudgetReached and the
pipeline answers without the LLM, as when Groq is down.
"""

import json
import os
import threading
from datetime import datetime, timezone

DAYS_KEPT = 7
DAILY_LIMIT = int(os.getenv("GROQ_DAILY_LIMIT", "90"))


class BudgetReached(Exception):
    """The model used its calls for today."""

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


def _within_budget(model: str) -> bool:
    """True if the model may be called again today. Otherwise counts the skipped call."""
    if DAILY_LIMIT <= 0:
        return True
    with _lock:
        day = _days.setdefault(datetime.now(timezone.utc).date().isoformat(), {})
        counts = day.get(model, {})
        if counts.get("calls", 0) < DAILY_LIMIT:
            return True
        counts["over_budget"] = counts.get("over_budget", 0) + 1
        return False


def create(client, **request):
    """client.chat.completions.create, counted, and refused past the daily budget."""
    model = request["model"]
    if not _within_budget(model):
        raise BudgetReached(f"{model} reached its {DAILY_LIMIT} calls for today")
    try:
        raw = client.chat.completions.with_raw_response.create(**request)
    except Exception as error:
        record(model, getattr(getattr(error, "response", None), "headers", None), error=type(error).__name__)
        raise
    response = raw.parse()
    record(model, raw.headers, tokens=getattr(response.usage, "total_tokens", 0) or 0)
    return response
