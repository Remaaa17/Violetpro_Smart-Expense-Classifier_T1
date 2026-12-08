---
title: Smart Expense Classifier
emoji: 💳
colorFrom: blue
colorTo: purple
sdk: docker
app_port: 7860
pinned: false
license: mit
---

# Smart Expense Classifier API

AI-powered expense classification supporting **English**, **Arabic**, and **Arabic-English code-switching**.

## Features
- 4 prediction endpoints (default, english, arabic, mixed)
- 97%+ accuracy universal model (Logistic Regression + TF-IDF)
- Batch prediction (up to 100 transactions)
- AI-powered spelling correction via Groq API
- Language auto-detection

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/predict` | Default prediction |
| POST | `/api/v1/predict/english` | English optimized |
| POST | `/api/v1/predict/arabic` | Arabic optimized |
| POST | `/api/v1/predict/mixed` | Code-switched optimized |
| POST | `/api/v1/predict/batch` | Batch prediction |
| GET | `/api/v1/categories` | Available categories |
| GET | `/api/v1/models` | Model info |

## Example

```json
POST /api/v1/predict
{
  "text": "دفعت فلوس في McDonald's",
  "enable_spelling_correction": false
}
```

## Setup Secret

Set the `GROQ_API_KEY` secret in Space Settings → Variables and secrets.

Full interactive docs available at `/docs`.
