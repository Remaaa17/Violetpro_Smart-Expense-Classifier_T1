---
title: Smart Expense Classifier
emoji: 💳
colorFrom: purple
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
license: mit
---

# Smart Expense Classifier API

AI-powered expense classification for **English**, **Arabic**, and **Arabic-English code-switched** transactions.

## Model

- **Algorithm:** Logistic Regression + TF-IDF
- **Dataset:** 540,000 transactions — EN 45% / AR 30% / Mixed 25%
- **Categories:** 10
- **Test Accuracy:** 99.86%
- **Inference:** ~1.1 ms per prediction

## Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/api/v1/health` | Open | Health check |
| POST | `/api/v1/predict` | X-API-Key | Default prediction |
| POST | `/api/v1/predict/english` | X-API-Key | English optimized |
| POST | `/api/v1/predict/arabic` | X-API-Key | Arabic optimized |
| POST | `/api/v1/predict/mixed` | X-API-Key | Code-switched |
| POST | `/api/v1/predict/multi` | X-API-Key | Multi-expense splitting |
| POST | `/api/v1/predict/batch` | X-API-Key | Batch (up to 100) |
| GET | `/api/v1/categories` | Open | Available categories |
| GET | `/docs` | Open | Swagger UI |

## Example

```json
POST /api/v1/predict
Headers: X-API-Key: your_key

{
  "text": "دفعت فلوس في McDonald's",
  "enable_spelling_correction": false
}
```

## Setup Secrets

Set these in Space Settings → Variables and secrets:
- `GROQ_API_KEY` — for spelling correction
- `API_KEYS` — your API key (comma-separated if multiple)

## Categories

Food & Dining, Transportation, Shopping & Retail, Utilities & Services,
Healthcare & Medical, Entertainment & Recreation, Income,
Charity & Donations, Financial Services, Government & Legal
