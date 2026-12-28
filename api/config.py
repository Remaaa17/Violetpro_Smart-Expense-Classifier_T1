"""Settings, read from the environment or the .env file."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

VERSION = "2.4.0"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
# Empty means open access, for local use and the public demo.
API_KEYS = [key.strip() for key in os.getenv("API_KEYS", "").split(",") if key.strip()]
DASHBOARD_DIR = BASE_DIR / "dashboard" / "dist"
