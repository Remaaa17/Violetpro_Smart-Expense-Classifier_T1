# ─────────────────────────────────────────────────────────────
# Smart Expense Classifier — Full Pipeline Docker Image
#
# Pipeline layers:
#   Layer 1 : Input validation          (api/main.py)
#   Layer 2 : Spelling correction       (src/spelling_correction.py + Groq API key via env)
#   Layer 3 : Text preprocessing        (src/pipeline.py → TextPreprocessor)
#   Layer 4 : Language detection        (src/pipeline.py → InputValidator)
#   Layer 5a: Universal model inference (models/universal/ → 3 pkl files)
#   Layer 5b: Language routing          (models/arabic_models/ + validation_models/ + complex_cs/)
#   Layer 6 : Response formatting       (api/models.py → PredictionData)
#
# Runtime env vars required:
#   GROQ_API_KEY  — Groq API key for spelling correction (Layer 2)
#   API_KEYS      — comma-separated keys for X-API-Key header auth
# ─────────────────────────────────────────────────────────────

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

# ── 1. Python dependencies (cached layer) ────────────────────
COPY api_docs/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --timeout=120 -r requirements.txt

# ── 2. API layer ──────────────────────────────────────────────
COPY api/ ./api/

# ── 3. Pipeline layer ─────────────────────────────────────────
COPY src/ ./src/

# ── 4a. Universal model (Layer 5a) ────────────────────────────
#        universal_logistic_regression.pkl  782 KB
#        universal_tfidf_vectorizer.pkl     441 KB
#        universal_label_encoder.pkl        0.7 KB
COPY models/universal/ ./models/universal/

# ── 4b. Arabic-specific model (Layer 5b — routed when Arabic low-confidence)
#        arabic_balanced_classifier.joblib  67 KB  (sklearn Pipeline with vectorizer built-in)
#        arabic_balanced_vectorizer.joblib  39 KB
#        arabic_balanced_metadata.json      0.7 KB
COPY models/arabic_models/arabic_balanced_classifier.joblib  ./models/arabic_models/arabic_balanced_classifier.joblib
COPY models/arabic_models/arabic_balanced_vectorizer.joblib  ./models/arabic_models/arabic_balanced_vectorizer.joblib
COPY models/arabic_models/arabic_balanced_metadata.json      ./models/arabic_models/arabic_balanced_metadata.json

# ── 4c. English-specific model (Layer 5b — routed when English low-confidence)
#        linear_svm.pkl        106 KB
#        tfidf_vectorizer.pkl   80 KB
#        label_encoder.pkl      0.6 KB
COPY models/validation_models/linear_svm.pkl       ./models/validation_models/linear_svm.pkl
COPY models/validation_models/tfidf_vectorizer.pkl ./models/validation_models/tfidf_vectorizer.pkl
COPY models/validation_models/label_encoder.pkl    ./models/validation_models/label_encoder.pkl

# ── 4d. Mixed/code-switched model (Layer 5b — routed when mixed low-confidence)
#        naive_bayes.pkl        100 KB
#        tfidf_vectorizer.pkl    38 KB
#        label_encoder.pkl       0.6 KB
COPY models/complex_codeswitched_models/naive_bayes.pkl      ./models/complex_codeswitched_models/naive_bayes.pkl
COPY models/complex_codeswitched_models/tfidf_vectorizer.pkl ./models/complex_codeswitched_models/tfidf_vectorizer.pkl
COPY models/complex_codeswitched_models/label_encoder.pkl    ./models/complex_codeswitched_models/label_encoder.pkl

# ── 5. Environment template (real keys injected at runtime) ───
COPY .env.example ./.env

# ── 6. Server config ──────────────────────────────────────────
ENV HOST=0.0.0.0 \
    PORT=8000 \
    WORKERS=1

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/v1/health')" || exit 1

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
