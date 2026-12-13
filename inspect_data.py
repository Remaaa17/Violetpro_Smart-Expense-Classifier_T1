import csv
from pathlib import Path

BASE = Path(__file__).parent

files = {
    "huggingface_10k": "data/raw/huggingface_sample_10k.csv",
    "complex_cs_100k": "data/raw/complex_codeswitched_100k.csv",
    "arabic_only":     "data/raw/arabic_only_transactions.csv",
}

for name, path in files.items():
    p = BASE / path
    with open(p, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"\n=== {name} ({len(rows)} rows) ===")
    print("Columns:", list(rows[0].keys()))
    # find text column
    text_col = None
    for c in rows[0].keys():
        if any(k in c.lower() for k in ["text","desc","trans","query","narr"]):
            text_col = c
            break
    if not text_col:
        text_col = list(rows[0].keys())[0]
    print("Text column:", text_col)
    for r in rows[:4]:
        print(" ", r[text_col], "=>", r.get("category",""))
    lengths = [len(r[text_col]) for r in rows]
    print(f"Length: min={min(lengths)} avg={int(sum(lengths)/len(lengths))} max={max(lengths)}")
    # category distribution
    from collections import Counter
    cats = Counter(r.get("category","") for r in rows)
    for cat, count in sorted(cats.items()):
        print(f"  {cat}: {count}")
