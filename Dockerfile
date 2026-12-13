# ─────────────────────────────────────────────────────────────
# Smart Expense Classifier — Full Pipeline Docker Image
#
# Layers included:
#   Layer 1: Input validation          (api/main.py)
#   Layer 2: Spelling correction       (src/spelling_correction.py + Groq API key via env)
#   Layer 3: Text preprocessing        (src/pipeline.py → TextPreprocessor)
#   Layer 4: Language detection        (src/pipeline.py → InputValidator)
#   Layer 5: TF-IDF + Model inference  (models/universal/ → 3 pkl files)
#   Layer 6: Response formatting       (api/models.py → PredictionData)
#
# Runtime env vars required:
#   GROQ_API_KEY  — for spelling correction (Layer 2)
#   API_KEYS      — comma-separated keys for X-API-Key auth
# ─────────────────────────────────────────────────────────────

FROM python:3.11-slim

# Best practice: no .pyc files, unbuffered stdout for logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

# ── 1. Install Python dependencies (cached layer) ────────────
COPY api_docs/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --timeout=120 -r requirements.txt

# ── 2. API layer (FastAPI endpoints, config, schemas) ─────────
COPY api/ ./api/

# ── 3. Pipeline layer (preprocessing, spelling, inference) ────
COPY src/ ./src/

# ── 4. Model files (universal model — 3 files, ~1.2 MB total) ─
COPY models/universal/ ./models/universal/

# ── 5. Environment template (real keys injected at runtime) ───
COPY .env.example ./.env

# ── 6. Server config ──────────────────────────────────────────
ENV HOST=0.0.0.0 \
    PORT=8000 \
    WORKERS=1

EXPOSE 8000

# Healthcheck — container is healthy when the API responds
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/v1/health')" || exit 1

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
