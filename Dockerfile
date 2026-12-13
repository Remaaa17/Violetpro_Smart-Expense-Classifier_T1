FROM python:3.11-slim

WORKDIR /app

# Install dependencies first (cached layer)
COPY api_docs/requirements.txt .
RUN pip install --no-cache-dir --timeout=120 -r requirements.txt

# Copy source code
COPY api/        ./api/
COPY src/        ./src/

# Copy only the universal model (smallest complete set)
COPY models/universal/ ./models/universal/

# Copy env example — real keys injected at runtime via env vars
COPY .env.example .env

ENV HOST=0.0.0.0
ENV PORT=8000
ENV WORKERS=1
ENV PYTHONPATH=/app

EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
