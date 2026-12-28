# API and dashboard in one image. The same image runs locally and on Hugging Face Spaces.
#
#   docker compose up --build      then open http://localhost:8000/dashboard/
#
# Optional settings: GROQ_API_KEY (LLM fallback), API_KEYS (protects the API).

FROM node:22-slim AS dashboard
WORKDIR /dashboard
COPY dashboard/package.json dashboard/package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci --fetch-retries 10
COPY dashboard/ ./
RUN npm run build

FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

# Security fixes for the Debian system packages of the base image.
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

COPY api/requirements.txt ./
# setuptools 78.1.1 or newer fixes CVE-2025-47273 found by Docker Scout.
# For slow connections: the newer pip resumes a broken download, and the cache keeps finished files.
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --timeout 120 --retries 20 "pip>=25.2" "setuptools>=78.1.1" && \
    pip install --timeout 120 --resume-retries 50 -r requirements.txt

COPY api/ ./api/
COPY src/ ./src/
COPY models/ ./models/
COPY --from=dashboard /dashboard/dist ./dashboard/dist

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
