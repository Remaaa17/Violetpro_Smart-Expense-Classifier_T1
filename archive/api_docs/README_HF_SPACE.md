---
title: Smart Expense Classifier
emoji: 💳
colorFrom: purple
colorTo: blue
sdk: docker
app_port: 8000
base_path: /dashboard/
pinned: false
license: mit
---

# Smart Expense Classifier API

AI-powered expense classification for **English**, **Arabic**, and **Arabic-English code-switched** transactions.

## Model

- **Algorithm:** Logistic Regression + TF-IDF
- **Dataset:** 110,000 generated transactions in Arabic, English and mixed text
- **Categories:** 10
- **Accuracy:** 80% on 100 new handwritten sentences, before the LLM check
- **Inference:** ~2 ms per prediction, plus the LLM check when it is on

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

{
  "text": "دفعت فلوس في McDonald's",
  "enable_spelling_correction": true
}
```

## Setup Secrets

Set these in Space Settings → Variables and secrets:
- `GROQ_API_KEY` — turns on spelling correction and the LLM check
- `API_KEYS` — optional. Leave it empty for a public demo: the dashboard sends no key

## Categories

Food & Dining, Transportation, Shopping & Retail, Utilities & Services,
Healthcare & Medical, Entertainment & Recreation, Income,
Charity & Donations, Financial Services, Government & Legal
