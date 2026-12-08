# API Deployment Status & Future Work

## Current Status — Local Deployment

### How It Runs
- **Framework**: FastAPI
- **Server**: Uvicorn
- **Start command**: `python start_api.py`
- **URL**: `http://localhost:8000`
- **Port**: 8000, 4 workers

---

## Endpoints

### Prediction Endpoints (require `X-API-Key` header)

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/predict` | Default — any language |
| POST | `/api/v1/predict/english` | English optimized |
| POST | `/api/v1/predict/arabic` | Arabic optimized |
| POST | `/api/v1/predict/mixed` | Code-switched optimized |
| POST | `/api/v1/predict/batch` | Up to 100 transactions at once |

### Open Endpoints (no key required)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | Server status + uptime |
| GET | `/api/v1/categories` | 7 categories list |
| GET | `/api/v1/models` | Model info |
| GET | `/docs` | Swagger interactive UI |

---

## 6-Layer Pipeline

Every request passes through all 6 layers:

```
Request
  → Layer 1: Validation
              text length check, empty input check

  → Layer 2: Spelling Correction
              Groq AI correction (if enabled)
              dictionary fallback (if Groq unavailable)

  → Layer 3: Preprocessing
              lowercase (English/Mixed)
              Arabic normalization (alef variants, hamza, taa marbuta)
              remove diacritics (tashkeel)
              replace numbers with NUM token

  → Layer 4: Language Detection
              english / arabic / code-switched

  → Layer 5: Universal Model
              TF-IDF vectorizer → Linear SVM → Label encoder

  → Layer 6: Response
              category + confidence + top 3 predictions + timing breakdown
```

---

## Security

- All prediction endpoints require `X-API-Key` header
- No key → `401 Unauthorized`
- Wrong key → `401 Unauthorized`
- Keys stored in `.env` only — never committed to GitHub
- `.env` auto-loaded via python-dotenv at startup

---

## Future Work — Hugging Face Spaces

### Files Ready
| File | Purpose |
|---|---|
| `Dockerfile.hf` | Configured for port 7860 (HF requirement) |
| `README_HF_SPACE.md` | Space metadata (title, emoji, sdk: docker) |
| `requirements.txt` | Trimmed to essentials |

### Steps Remaining
1. Create account at huggingface.co
2. Create new Space → Docker → Public
3. Get access token (write permission)
4. Rename `Dockerfile.hf` → `Dockerfile`
5. Push code to the Space repo via git:
```bash
git remote add space https://USERNAME:hf_TOKEN@huggingface.co/spaces/USERNAME/smart-expense-classifier
git push space main
```
6. Set secrets in Space Settings:
   - `GROQ_API_KEY` = your Groq key
   - `API_KEYS` = your API key

### Result
```
https://USERNAME-smart-expense-classifier.hf.space/docs
```

### Characteristics
- Free forever
- Never sleeps
- Global access
- No credit card required
- Cold start on first boot: 2–3 minutes
- RAM: ~16GB shared (model files ~400MB — loads fine)

---

## Future Work — Fly.io

### Files Ready
| File | Purpose |
|---|---|
| `Dockerfile` | Standard Docker build |
| `fly.toml` | Fly configuration (region, VM size, HTTPS, auto-stop) |
| `flyctl` | Installed at `C:\Users\Cairo Lap\.fly\bin` |

### fly.toml Configuration
- Region: `lhr` (London — closest to Saudi/Egypt)
- VM: `shared-cpu-1x`, 512MB RAM
- Auto-stop when idle, auto-start on request
- HTTPS enforced
- Min machines running: 1

### Steps Remaining
1. Sign up at fly.io (credit card required — stays free at low usage)
2. Authenticate:
```bash
flyctl auth login
```
3. Deploy:
```bash
flyctl deploy
```
4. Set secrets:
```bash
flyctl secrets set GROQ_API_KEY=your_key
flyctl secrets set API_KEYS=your_key
```

### Result
```
https://smart-expense-classifier.fly.dev/docs
```

### Characteristics
- Custom subdomain
- Faster cold starts (~5 seconds)
- More control (scale up, add regions)
- 3 free VMs included
- Auto-sleep after 15 min idle (disable by setting `min_machines_running = 1` in fly.toml)

---

## Deployment Comparison

| | Local (current) | Hugging Face Spaces | Fly.io |
|---|---|---|---|
| **Status** | Running | Files ready | Files ready |
| **Cost** | Free | Free forever | Free (low usage) |
| **Credit card** | No | No | Yes |
| **Public URL** | No | Yes | Yes |
| **Sleeps** | No | No | Yes (15 min idle) |
| **Cold start** | None | 2–3 min (first boot) | ~5 sec |
| **Setup time left** | Done | ~15 min | ~20 min |
| **Best for** | Demo (no network risk) | Long-term backup URL | Production use |

---

## Recommendation

| Timeline | Action |
|---|---|
| **Tomorrow (presentation)** | Use local `localhost:8000` — safest, no network dependency |
| **This week** | Deploy to Hugging Face Spaces — free, permanent URL, no credit card |
| **Next week** | Deploy to Fly.io — better for production, custom domain |
