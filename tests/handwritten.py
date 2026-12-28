"""The handwritten test sentences. Nobody generated them from a template, so they give the realistic accuracy."""

import csv
from pathlib import Path
from typing import List, Tuple

HERE = Path(__file__).parent


def load(name: str) -> List[Tuple[str, str]]:
    with open(HERE / "handwritten" / f"{name}.csv", encoding="utf-8") as f:
        return [(row["text"], row["category"]) for row in csv.DictReader(f)]


# blind.csv has 199 more sentences. They were written and locked before the final model was trained.
# Keep them out of load_all and never use their words to improve the training data.


def load_all() -> List[Tuple[str, str]]:
    """Every sentence once: conversational (85), stress (typos, slang, very short) and everyday (100)."""
    return list(dict(load("conversational") + load("stress") + load("everyday")).items())
