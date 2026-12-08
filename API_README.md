# Smart Expense Classifier API

Production-ready REST API for AI-powered expense classification with Arabic-English code-switching support.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update:

```bash
cp .env.example .env
```

Edit `.env`:
```env
GROQ_API_KEY=your_groq_api_key_here
```

### 3. Run the API

```bash
# Development mode (with auto-reload)
python api/main.py

# Production mode
uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 4. Access Documentation

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/api/v1/health

---

## 📡 API Endpoints

### 1. Health Check

```http
GET /api/v1/health
```

**Response:**
```json
{
  "status": "healthy",
  "api_version": "1.0.0",
  "models_loaded": true,
  "uptime_seconds": 3600.5,
  "total_requests": 15423,
  "avg_response_time_ms": 2.15
}
```

---

### 2. Single Prediction

```http
POST /api/v1/predict
Content-Type: application/json

{
  "text": "دفعت فلوس في McDonald's",
  "enable_spelling_correction": true,
  "language": "auto"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "category": "Food & Dining",
    "confidence": 0.997,
    "original_text": "دفعت فلوس في McDonald's",
    "corrected_text": "دفعت فلوس في McDonald's",
    "language": "code_switched",
    "corrections_made": [],
    "spelling_method": "ai",
    "top_3_predictions": [
      {
        "category": "Food & Dining",
        "confidence": 0.997
      },
      {
        "category": "Shopping & Retail",
        "confidence": 0.0025
      },
      {
        "category": "Transportation",
        "confidence": 0.0005
      }
    ],
    "processing_time_ms": 186.88,
    "layer_times": {
      "validation": 0.05,
      "spelling_correction": 185.00,
      "preprocessing": 0.10,
      "feature_extraction": 1.20,
      "model_inference": 0.53
    },
    "model_used": "logistic_regression",
    "model_version": "1.0.0",
    "api_version": "1.0.0",
    "timestamp": "2026-12-07T22:30:45.123Z"
  },
  "error": null
}
```

---

### 3. Batch Prediction

```http
POST /api/v1/predict/batch
Content-Type: application/json

{
  "transactions": [
    {
      "id": "txn_001",
      "text": "paid for uber ride"
    },
    {
      "id": "txn_002",
      "text": "دفعت electricity bill"
    },
    {
      "id": "txn_003",
      "text": "bought groceries"
    }
  ],
  "enable_spelling_correction": false
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "results": [
      {
        "id": "txn_001",
        "category": "Transportation",
        "confidence": 0.998,
        "language": "english",
        "processing_time_ms": 2.15
      },
      {
        "id": "txn_002",
        "category": "Utilities & Services",
        "confidence": 0.920,
        "language": "code_switched",
        "processing_time_ms": 2.08
      },
      {
        "id": "txn_003",
        "category": "Shopping & Retail",
        "confidence": 0.985,
        "language": "english",
        "processing_time_ms": 2.12
      }
    ],
    "total_processed": 3,
    "total_time_ms": 6.35,
    "avg_time_per_transaction_ms": 2.12
  },
  "error": null
}
```

---

### 4. Get Categories

```http
GET /api/v1/categories
```

**Response:**
```json
{
  "categories": [
    "Food & Dining",
    "Shopping & Retail",
    "Transportation",
    "Utilities & Services",
    "Entertainment & Recreation",
    "Healthcare & Medical",
    "Income"
  ],
  "total": 7
}
```

---

### 5. Get Models Info

```http
GET /api/v1/models
```

**Response:**
```json
{
  "models": [
    {
      "name": "logistic_regression",
      "version": "1.0.0",
      "accuracy": 0.972,
      "size_kb": 105.76,
      "avg_inference_time_ms": 0.53
    }
  ],
  "active_model": "logistic_regression"
}
```

---

## 🧪 Testing

### Run Test Suite

```bash
python test_api.py
```

### cURL Examples

**Health Check:**
```bash
curl http://localhost:8000/api/v1/health
```

**Single Prediction:**
```bash
curl -X POST "http://localhost:8000/api/v1/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "paid for uber ride",
    "enable_spelling_correction": false
  }'
```

**Batch Prediction:**
```bash
curl -X POST "http://localhost:8000/api/v1/predict/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "transactions": [
      {"id": "1", "text": "paid for uber"},
      {"id": "2", "text": "bought groceries"}
    ]
  }'
```

---

## 🐍 Python Client Example

```python
import requests

API_URL = "http://localhost:8000"

def classify_transaction(text):
    response = requests.post(
        f"{API_URL}/api/v1/predict",
        json={"text": text, "enable_spelling_correction": False}
    )
    
    if response.status_code == 200:
        data = response.json()
        if data['success']:
            result = data['data']
            print(f"Category: {result['category']}")
            print(f"Confidence: {result['confidence']:.1%}")
            return result
    
    return None

# Test
classify_transaction("paid for uber ride")
```

---

## 🌐 JavaScript Client Example

```javascript
const API_URL = "http://localhost:8000";

async function classifyTransaction(text) {
  const response = await fetch(`${API_URL}/api/v1/predict`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      text: text,
      enable_spelling_correction: false
    })
  });
  
  const data = await response.json();
  
  if (data.success) {
    console.log(`Category: ${data.data.category}`);
    console.log(`Confidence: ${(data.data.confidence * 100).toFixed(1)}%`);
    return data.data;
  }
  
  return null;
}

// Test
classifyTransaction("paid for uber ride");
```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `8000` | Server port |
| `WORKERS` | `4` | Number of worker processes |
| `GROQ_API_KEY` | - | Groq API key for spelling correction |
| `RATE_LIMIT_PER_MINUTE` | `100` | Rate limit per minute |
| `CORS_ORIGINS` | `*` | Allowed CORS origins |
| `LOG_LEVEL` | `INFO` | Logging level |

### Model Configuration

The API uses the **Validation Logistic Regression** model:
- **Accuracy:** 97.2% average
- **Size:** 106 KB
- **Speed:** 0.53ms inference time
- **Languages:** English, Arabic, Code-Switched

---

## 📊 Performance

### Benchmarks

| Metric | Without Spelling | With Spelling |
|--------|------------------|---------------|
| **Response Time** | 1.96ms | 186.96ms |
| **Throughput** | 2,000+ req/sec | 100+ req/sec |
| **Memory Usage** | 44 KB/request | 46 KB/request |
| **CPU Usage** | Low | Medium |

### Optimization Tips

1. **Disable Spelling Correction** for real-time applications (95% faster)
2. **Use Batch Endpoint** for processing multiple transactions
3. **Enable Caching** (Redis) for repeated queries
4. **Scale Horizontally** with multiple workers

---

## 🐳 Docker Deployment

### Build Image

```bash
docker build -t expense-classifier:1.0.0 .
```

### Run Container

```bash
docker run -d \
  -p 8000:8000 \
  -e GROQ_API_KEY=your_key \
  --name expense-classifier \
  expense-classifier:1.0.0
```

---

## 🚀 Production Deployment

### Option 1: Traditional Server (DigitalOcean)

```bash
# Install dependencies
sudo apt update
sudo apt install python3-pip nginx

# Clone repository
git clone your-repo-url
cd Smart-Expense-Classifier

# Install packages
pip3 install -r requirements.txt

# Setup systemd service
sudo nano /etc/systemd/system/expense-classifier.service

# Start service
sudo systemctl enable expense-classifier
sudo systemctl start expense-classifier

# Configure nginx
sudo nano /etc/nginx/sites-available/expense-classifier
sudo systemctl restart nginx
```

### Option 2: AWS Lambda

```bash
# Package for Lambda
pip install -r requirements.txt -t package/
cp -r api/ models/ src/ package/

# Create deployment package
cd package
zip -r ../function.zip .

# Deploy
aws lambda create-function \
  --function-name expense-classifier \
  --runtime python3.11 \
  --handler lambda_handler.handler \
  --zip-file fileb://function.zip
```

---

## 🔐 Security

### API Key Authentication (Optional)

Enable by setting `API_KEYS` environment variable:

```env
API_KEYS=key1,key2,key3
```

Usage:
```bash
curl -H "X-API-Key: key1" http://localhost:8000/api/v1/predict
```

### Rate Limiting

Default: 100 requests per minute per IP

Customize:
```env
RATE_LIMIT_PER_MINUTE=200
```

---

## 📝 Error Handling

### Error Response Format

```json
{
  "success": false,
  "error": "Error message",
  "detail": "Detailed error information"
}
```

### Common Error Codes

| Code | Description |
|------|-------------|
| `400` | Bad Request (invalid input) |
| `401` | Unauthorized (invalid API key) |
| `429` | Too Many Requests (rate limit exceeded) |
| `500` | Internal Server Error |

---

## 📈 Monitoring

### Health Endpoint

Monitor API health:
```bash
watch -n 5 'curl http://localhost:8000/api/v1/health'
```

### Metrics

The API exposes Prometheus metrics at `/metrics`:
- Request count
- Response time histogram
- Error count
- Active connections

---

## 🛠️ Troubleshooting

### API won't start

**Issue:** Model files not found

**Solution:**
```bash
# Check model files exist
ls -la models/validation_models/

# Should contain:
# - logistic_regression.pkl
# - tfidf_vectorizer.pkl
# - label_encoder.pkl
```

### Slow predictions

**Issue:** Spelling correction enabled

**Solution:** Disable for faster response
```json
{
  "text": "...",
  "enable_spelling_correction": false
}
```

### Import errors

**Issue:** Module not found

**Solution:**
```bash
# Ensure PYTHONPATH includes project root
export PYTHONPATH="${PYTHONPATH}:/path/to/Smart-Expense-Classifier"
```

---

## 📚 Additional Resources

- **Architecture Documentation:** `QUERY_FLOW_ARCHITECTURE.md`
- **Deployment Guide:** `DEPLOYMENT_ARCHITECTURE.md`
- **Model Analysis:** `COMPLETE_MODEL_ANALYSIS.md`
- **API Specification:** http://localhost:8000/docs

---

## 🤝 Support

For issues or questions:
1. Check the documentation
2. Review error logs
3. Test with `test_api.py`
4. Check model files are present

---

**Version:** 1.0.0  
**Last Updated:** December 7, 2026  
**Status:** Production Ready ✅
