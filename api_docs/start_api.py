"""
Startup script for Smart Expense Classifier API
"""

import os
import sys
import subprocess
from pathlib import Path

# Project root is one level above api_docs/
ROOT = Path(__file__).parent.parent


def check_dependencies():
    required = ['fastapi', 'uvicorn', 'pydantic', 'joblib', 'sklearn', 'groq']
    missing  = [p for p in required if not _can_import(p)]
    if missing:
        print("Missing packages: " + ", ".join(missing))
        print("Run: python -m pip install " + " ".join(missing))
        return False
    return True


def _can_import(name):
    try:
        __import__(name)
        return True
    except ImportError:
        return False


def check_model_files():
    models_dir = ROOT / "models" / "universal"
    required   = [
        "universal_logistic_regression.pkl",
        "universal_tfidf_vectorizer.pkl",
        "universal_label_encoder.pkl",
    ]
    missing = [str(models_dir / f) for f in required if not (models_dir / f).exists()]
    if missing:
        print("Missing model files:")
        for f in missing:
            print("  - " + f)
        return False
    return True


def check_env_file():
    env_file = ROOT / ".env"
    if not env_file.exists():
        example = ROOT / ".env.example"
        if example.exists():
            import shutil
            shutil.copy(example, env_file)
            print("Created .env from .env.example — update GROQ_API_KEY if needed.")
        else:
            print("Warning: .env not found, continuing without it.")
    return True


def start_api(port=8000, reload=False):
    cmd = [
        sys.executable, "-m", "uvicorn", "api.main:app",
        "--host", "0.0.0.0",
        "--port", str(port),
    ]
    if reload:
        cmd.append("--reload")

    print("=" * 60)
    print("Smart Expense Classifier API")
    print("=" * 60)
    print("URL  : http://localhost:" + str(port))
    print("Docs : http://localhost:" + str(port) + "/docs")
    print("=" * 60)
    print("Press Ctrl+C to stop")
    print()

    try:
        subprocess.run(cmd, cwd=str(ROOT))
    except KeyboardInterrupt:
        print("\nShutting down...")


def main():
    print("Smart Expense Classifier API — Startup")
    print("=" * 60)

    print("\n1. Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    print("   OK — all dependencies installed")

    print("\n2. Checking model files...")
    if not check_model_files():
        sys.exit(1)
    print("   OK — model files found")

    print("\n3. Checking configuration...")
    check_env_file()
    print("   OK — configuration ready")

    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port",   type=int,  default=8000)
    parser.add_argument("--reload", action="store_true")
    args = parser.parse_args()

    print("\n4. Starting API server...")
    start_api(port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()
