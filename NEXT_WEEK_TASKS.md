# Next Week Tasks - December 4-11, 2026

## Overview
Focus: Production deployment preparation with spelling correction and API development

---

## Task 1: Spelling Correction via Groq API

### Objective
Improve model accuracy by preprocessing user queries with AI-powered spelling correction before classification

### Why This Matters
- Users often make spelling mistakes in transaction descriptions
- Misspellings confuse ML models and reduce accuracy
- Groq API can correct both Arabic and English errors
- Expected accuracy improvement: 83% → 86-88%

### Implementation Steps

#### Step 1: Groq API Setup
```bash
# Install Groq SDK
pip install groq

# Add to .env file
GROQ_API_KEY=your_groq_api_key_here
```

#### Step 2: Create Spelling Correction Module
**File:** `src/spelling_correction.py`

```python
import os
from groq import Groq

class SpellingCorrector:
    def __init__(self):
        self.client = Groq(api_key=os.getenv('GROQ_API_KEY'))
    
    def correct(self, text, language='auto'):
        """
        Correct spelling mistakes in transaction text
        
        Args:
            text: Original transaction text
            language: 'auto', 'en', 'ar', or 'mixed'
        
        Returns:
            corrected_text: Text with spelling corrections
            corrections_made: List of corrections
            confidence: Correction confidence score
        """
        # API call to Groq for spelling correction
        pass
```

#### Step 3: Integration Pipeline
```
User Input → Spelling Correction (Groq) → Corrected Text → TF-IDF → ML Model → Prediction
```

#### Step 4: Testing
Create test dataset with common mistakes:
- English: "resturant" → "restaurant", "payed" → "paid"
- Arabic: "مطعم" variations with diacritics
- Mixed: "دفعت في resturant" → "دفعت في restaurant"

Test 50 misspelled samples and measure accuracy improvement

#### Step 5: Gradio Integration
Add to presentation demo:
- Checkbox: "Enable spelling correction"
- Show original vs corrected text
- Display corrections made
- Compare predictions with/without correction

### Expected Results
- Baseline accuracy: 83.21%
- With spelling correction: 86-88%
- API response time: < 500 ms
- Total pipeline time: < 1 second

### Deliverables
- [ ] `src/spelling_correction.py` - Groq API module
- [ ] `test_spelling_correction.py` - Test script
- [ ] `demo_codeswitching_with_spelling.py` - Updated demo
- [ ] `SPELLING_CORRECTION_RESULTS.md` - Performance report

---

## Task 2: Model Size Analysis & Deployment Optimization

### Objective
Analyze all models to determine which is best for server deployment based on size, speed, and accuracy

### Why This Matters
- Server costs depend on memory and CPU usage
- API response time affects user experience
- Model size impacts deployment options (Lambda, Edge, Cloud)
- Need data-driven deployment decision

### Analysis Required

#### Current Model Inventory
| Model | File Size | Accuracy | Response Time | Memory Usage |
|-------|-----------|----------|---------------|--------------|
| Naive Bayes | 100 KB | 83.21% | 2.78 ms | ? |
| Linear SVM | 50 KB | 82.37% | 2.13 ms | ? |
| Logistic Regression | 50 KB | 82.32% | 2.18 ms | ? |
| LightGBM | 2.5 MB | 82.61% | 20.88 ms | ? |
| TF-IDF Vectorizer | 38 KB | - | - | ? |
| Label Encoder | 0.6 KB | - | - | ? |

#### Metrics to Measure
1. **File Size** (already known)
2. **Memory Usage** (RAM consumption during inference)
3. **Load Time** (time to load model from disk)
4. **Cold Start Time** (first prediction after load)
5. **Batch Performance** (10, 100, 1000 predictions)
6. **Concurrent Request Handling**

### Optimization Techniques

#### 1. Feature Reduction
**Current:** TF-IDF with 5000 features
**Test:** Reduce to 3000, 2000, 1000 features
**Goal:** Find minimum features with < 1% accuracy loss

#### 2. Quantization
**Current:** float32 (32-bit floats)
**Test:** Convert to float16 (16-bit)
**Expected:** 50% size reduction, negligible accuracy loss

#### 3. Model Compression
- Prune low-weight features
- Compress sparse matrices
- Remove redundant parameters

#### 4. Format Conversion
**Test:** Convert to ONNX (Open Neural Network Exchange)
**Benefits:**
- Faster inference
- Cross-platform compatibility
- Optimized for production

### Deployment Scenarios

#### Scenario 1: Serverless (AWS Lambda, Azure Functions)
**Constraints:**
- Size limit: 50-250 MB
- Memory limit: 128 MB - 10 GB
- Cold start critical
- Pay per request

**Recommended Model:** Linear SVM (50 KB, fastest)

#### Scenario 2: Cloud Server (AWS EC2, DigitalOcean)
**Constraints:**
- Monthly cost based on memory
- Need balance of accuracy and speed
- No strict size limits

**Recommended Model:** Naive Bayes (100 KB, best accuracy)

#### Scenario 3: Edge Deployment (Mobile, IoT)
**Constraints:**
- Very limited memory (< 100 MB)
- CPU-only (no GPU)
- Battery life matters

**Recommended Model:** Linear SVM (50 KB, lightweight)

#### Scenario 4: High-Traffic API (1000+ req/sec)
**Constraints:**
- Low latency critical (< 10 ms)
- Horizontal scaling needed
- Load balancer compatible

**Recommended Model:** Naive Bayes or Linear SVM

### Deliverables
- [ ] `scripts/analyze_model_deployment.py` - Analysis script
- [ ] `DEPLOYMENT_ANALYSIS_REPORT.md` - Full analysis
- [ ] `DEPLOYMENT_RECOMMENDATIONS.md` - Scenario-based recommendations
- [ ] Optimized models in `models/optimized/`

---

## Task 3: REST API Development

### Objective
Create production-ready REST API for model deployment, making models accessible to any website or application

### Why This Matters
- APIs enable integration with any platform (web, mobile, desktop)
- RESTful design is industry standard
- Proper API makes project production-ready
- Demonstrates full-stack ML deployment skills

### API Architecture

#### Technology Stack
- **Framework:** FastAPI (modern, fast, automatic docs)
- **Server:** Uvicorn (ASGI server)
- **Authentication:** API Key based
- **Rate Limiting:** slowapi middleware
- **Caching:** Redis (optional)
- **Monitoring:** Prometheus + Grafana (optional)

#### API Endpoints

### 1. Single Prediction Endpoint
```http
POST /api/v1/predict
Content-Type: application/json
X-API-Key: your_api_key

{
  "text": "دفعت فلوس في McDonald's",
  "enable_spelling_correction": true,
  "language": "auto",
  "model": "naive_bayes"
}

Response 200 OK:
{
  "success": true,
  "data": {
    "category": "Food & Dining",
    "confidence": 0.95,
    "original_text": "دفعت فلوس في McDonald's",
    "corrected_text": "دفعت فلوس في McDonald's",
    "language_detected": "code-switched",
    "model_used": "naive_bayes",
    "response_time_ms": 3.2,
    "timestamp": "2026-12-04T10:30:00Z"
  }
}
```

### 2. Batch Prediction Endpoint
```http
POST /api/v1/predict/batch
Content-Type: application/json
X-API-Key: your_api_key

{
  "transactions": [
    {"id": "txn_001", "text": "paid for uber ride"},
    {"id": "txn_002", "text": "دفعت electricity bill"},
    {"id": "txn_003", "text": "bought groceries at Carrefour"}
  ],
  "enable_spelling_correction": false,
  "model": "naive_bayes"
}

Response 200 OK:
{
  "success": true,
  "data": {
    "results": [
      {"id": "txn_001", "category": "Transportation", "confidence": 0.98},
      {"id": "txn_002", "category": "Bills & Utilities", "confidence": 0.92},
      {"id": "txn_003", "category": "Shopping", "confidence": 0.89}
    ],
    "total_processed": 3,
    "total_time_ms": 8.6,
    "avg_time_per_transaction_ms": 2.87
  }
}
```

### 3. Health Check Endpoint
```http
GET /api/v1/health

Response 200 OK:
{
  "status": "healthy",
  "models_loaded": ["naive_bayes", "linear_svm", "logistic_regression", "lightgbm"],
  "api_version": "1.0.0",
  "uptime_seconds": 3600,
  "total_requests": 15423,
  "avg_response_time_ms": 3.2
}
```

### 4. Model Information Endpoint
```http
GET /api/v1/models

Response 200 OK:
{
  "models": [
    {
      "name": "naive_bayes",
      "accuracy": 0.8321,
      "avg_response_time_ms": 2.78,
      "size_kb": 100,
      "status": "active",
      "requests_served": 5234
    },
    {
      "name": "linear_svm",
      "accuracy": 0.8237,
      "avg_response_time_ms": 2.13,
      "size_kb": 50,
      "status": "active",
      "requests_served": 3821
    }
  ]
}
```

### 5. Categories Endpoint
```http
GET /api/v1/categories

Response 200 OK:
{
  "categories": [
    "Food & Dining",
    "Transportation",
    "Shopping",
    "Bills & Utilities",
    "Entertainment",
    "Healthcare",
    "Income"
  ],
  "total": 7
}
```

### Project Structure
```
api/
├── main.py                 # FastAPI application entry point
├── config.py               # Configuration and environment variables
├── models.py               # Model loading and inference
├── schemas.py              # Pydantic models for request/response
├── auth.py                 # API key authentication
├── rate_limiter.py         # Rate limiting logic
├── spelling.py             # Groq spelling correction integration
├── utils.py                # Helper functions
├── requirements.txt        # Python dependencies
├── Dockerfile              # Docker container configuration
├── docker-compose.yml      # Multi-container setup
├── .env.example            # Environment variables template
└── tests/
    ├── test_endpoints.py   # Endpoint tests
    ├── test_models.py      # Model inference tests
    └── test_auth.py        # Authentication tests
```

### Security Features

#### 1. API Key Authentication
```python
# Generate API keys
api_key = "sk_live_" + secrets.token_urlsafe(32)

# Validate on each request
@app.middleware("http")
async def validate_api_key(request: Request, call_next):
    api_key = request.headers.get("X-API-Key")
    if not api_key or api_key not in valid_keys:
        return JSONResponse(status_code=401, content={"error": "Invalid API key"})
    return await call_next(request)
```

#### 2. Rate Limiting
```python
# Limit: 100 requests per minute per API key
from slowapi import Limiter
limiter = Limiter(key_func=get_api_key)

@app.post("/predict")
@limiter.limit("100/minute")
async def predict(request: PredictRequest):
    pass
```

#### 3. Input Validation
```python
from pydantic import BaseModel, validator

class PredictRequest(BaseModel):
    text: str
    enable_spelling_correction: bool = False
    
    @validator('text')
    def text_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Text cannot be empty')
        if len(v) > 500:
            raise ValueError('Text too long (max 500 characters)')
        return v
```

#### 4. Error Handling
```python
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "success": false,
            "error": "Internal server error",
            "message": str(exc),
            "timestamp": datetime.utcnow().isoformat()
        }
    )
```

### Testing Strategy

#### 1. Unit Tests
```python
# Test model loading
def test_load_models():
    models = load_all_models()
    assert len(models) == 4
    assert "naive_bayes" in models

# Test prediction
def test_predict():
    result = predict_transaction("paid for uber", "naive_bayes")
    assert result["category"] == "Transportation"
    assert result["confidence"] > 0.8
```

#### 2. Integration Tests
```python
from fastapi.testclient import TestClient

client = TestClient(app)

def test_predict_endpoint():
    response = client.post(
        "/api/v1/predict",
        json={"text": "paid for uber"},
        headers={"X-API-Key": "test_key"}
    )
    assert response.status_code == 200
    assert response.json()["success"] == true
```

#### 3. Load Testing
```python
# Using locust
from locust import HttpUser, task, between

class APIUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def predict(self):
        self.client.post(
            "/api/v1/predict",
            json={"text": "paid for uber"},
            headers={"X-API-Key": self.api_key}
        )
```

### Deployment Options

#### Option 1: Docker Container
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
# Build and run
docker build -t expense-classifier-api .
docker run -p 8000:8000 expense-classifier-api
```

#### Option 2: Heroku Deployment
```bash
# Create Procfile
echo "web: uvicorn main:app --host 0.0.0.0 --port $PORT" > Procfile

# Deploy
heroku create expense-classifier-api
git push heroku main
```

#### Option 3: AWS Lambda + API Gateway
```python
# Use Mangum adapter for AWS Lambda
from mangum import Mangum

handler = Mangum(app)
```

#### Option 4: Traditional Server (DigitalOcean, Linode)
```bash
# Install on Ubuntu server
sudo apt update
sudo apt install python3-pip nginx

# Set up systemd service
sudo nano /etc/systemd/system/expense-classifier.service

# Start service
sudo systemctl start expense-classifier
sudo systemctl enable expense-classifier
```

### Documentation

#### Automatic OpenAPI Docs
FastAPI generates interactive documentation automatically:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

#### Usage Examples

**Python Client:**
```python
import requests

API_URL = "http://localhost:8000/api/v1"
API_KEY = "your_api_key"

def classify_transaction(text):
    response = requests.post(
        f"{API_URL}/predict",
        json={"text": text},
        headers={"X-API-Key": API_KEY}
    )
    return response.json()

result = classify_transaction("paid for uber ride")
print(result["data"]["category"])  # Transportation
```

**JavaScript Client:**
```javascript
const API_URL = "http://localhost:8000/api/v1";
const API_KEY = "your_api_key";

async function classifyTransaction(text) {
  const response = await fetch(`${API_URL}/predict`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-API-Key': API_KEY
    },
    body: JSON.stringify({ text })
  });
  return await response.json();
}

const result = await classifyTransaction("paid for uber ride");
console.log(result.data.category);  // Transportation
```

**cURL Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/predict" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{"text": "paid for uber ride"}'
```

### Deliverables
- [ ] `api/` - Complete FastAPI application
- [ ] `API_DOCUMENTATION.md` - Usage guide
- [ ] `DEPLOYMENT_GUIDE.md` - Deployment instructions
- [ ] `Dockerfile` and `docker-compose.yml`
- [ ] Postman collection for testing
- [ ] OpenAPI specification file
- [ ] Client libraries (Python, JavaScript)

---

## Timeline

### Day 1-2: Spelling Correction
- Set up Groq API
- Build spelling correction module
- Test on 50 misspelled samples
- Integrate into demo

### Day 3-4: Model Optimization
- Analyze model sizes and memory
- Test compression techniques
- Create deployment recommendations

### Day 5-6: API Development
- Build FastAPI backend
- Implement all endpoints
- Add security features
- Write tests

### Day 7: Documentation & Testing
- Complete API documentation
- Load testing
- Deployment configurations
- Final presentation materials

### Day 8: Review
- Final testing
- Demo preparation
- Supervisor review

---

## Success Criteria

### Spelling Correction
- ✅ Accuracy improves by 3-5%
- ✅ API response time < 500 ms
- ✅ Handles Arabic and English errors
- ✅ Integrated into demo

### Model Optimization
- ✅ All models analyzed
- ✅ Clear deployment recommendations
- ✅ Compressed models ready
- ✅ Cost-benefit analysis complete

### API Development
- ✅ All endpoints functional
- ✅ Authentication working
- ✅ Rate limiting active
- ✅ Documentation complete
- ✅ Docker deployment tested
- ✅ Ready for production

---

## Resources Needed

### Accounts & Access
- Groq API account (free tier available)
- GitHub for code hosting
- Heroku/Render for deployment (free tier)
- Docker Hub for container registry

### Tools & Libraries
```txt
# requirements.txt additions
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-multipart==0.0.6
slowapi==0.1.9
redis==5.0.1
groq==0.1.0
pytest==7.4.3
httpx==0.25.1
locust==2.17.0
```

### Documentation Templates
- API documentation template
- Deployment guide template
- Usage examples
- Troubleshooting guide

---

## Expected Outcomes

### By End of Week
1. **Spelling correction** integrated and tested (86-88% accuracy)
2. **Model analysis** complete with deployment recommendations
3. **REST API** fully functional and documented
4. **Docker deployment** tested and working
5. **Production-ready** ML system

### Presentation Ready
- Live API demo
- Performance metrics
- Deployment options explained
- Real-world usage examples
- Cost analysis for different deployment scenarios

---

**Created:** December 3, 2026  
**Target Completion:** December 11, 2026  
**Status:** Ready to begin

