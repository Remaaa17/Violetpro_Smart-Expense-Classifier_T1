"""
Run all 4 steps in sequence.
Usage: python tests/run_all.py
"""
import subprocess, sys, time
from pathlib import Path

TESTS = Path(__file__).parent
STEPS = [
    ("01_prepare_data.py",  "Data preparation (clean, split, TF-IDF, SMOTE)"),
    ("02_train_models.py",  "Model training (LR, NB, SVM, LightGBM)"),
    ("03_evaluate.py",      "Full evaluation (train/val/test, overfit gap, charts)"),
    ("04_compare.py",       "Final comparison + winner selection + report"),
]

def run(script: str, desc: str):
    print(f"\n{'='*60}")
    print(f"  {desc}")
    print(f"  Script: tests/{script}")
    print(f"{'='*60}")
    t0  = time.time()
    res = subprocess.run(
        [sys.executable, str(TESTS / script)],
        cwd=str(TESTS.parent)
    )
    elapsed = round(time.time() - t0, 1)
    if res.returncode != 0:
        print(f"\n  FAILED in {elapsed}s — stopping.")
        sys.exit(1)
    print(f"\n  Completed in {elapsed}s")

if __name__ == "__main__":
    total_start = time.time()
    for script, desc in STEPS:
        run(script, desc)
    total = round(time.time() - total_start, 1)
    print(f"\n{'='*60}")
    print(f"ALL DONE in {total}s")
    print(f"Results: tests/results/")
    print(f"{'='*60}")
