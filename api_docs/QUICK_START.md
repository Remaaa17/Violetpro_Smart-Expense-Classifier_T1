# 🚀 Quick Start Guide

## Start the API in 3 Steps:

### Step 1: Run the API

```bash
python start_api.py
```

### Step 2: Open Documentation

Go to: **http://localhost:8000/docs**

### Step 3: Test with Demo

Open `demo.html` in your browser

---

## ✅ You're Done!

The API is now running and ready to use.

---

## 📝 Quick Test

### Using the web demo (easiest):

1. Open `demo.html` in browser
2. Enter: "paid for uber ride"
3. Click "Classify Transaction"
4. See result!

### Using cURL:

```bash
curl -X POST "http://localhost:8000/api/v1/predict" \
  -H "Content-Type: application/json" \
  -d '{"text": "paid for uber ride"}'
```

### Using Python:

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/predict",
    json={"text": "paid for uber ride"}
)

print(response.json())
```

---

## 📚 More Information

- **Full API Docs:** `API_README.md`
- **Architecture:** `QUERY_FLOW_ARCHITECTURE.md`
- **Deployment:** `DEPLOYMENT_ARCHITECTURE.md`
- **Model Analysis:** `COMPLETE_MODEL_ANALYSIS.md`

---

## 🎯 For Your Presentation

1. Run: `python start_api.py`
2. Open: `demo.html` in browser
3. Demo with examples:
   - English: "paid for uber ride"
   - Arabic: "دفعت فاتورة الكهرباء"
   - Mixed: "دفعت فلوس في McDonald's"
4. Show: http://localhost:8000/docs
5. Explain: 6-layer pipeline architecture

---

**That's it! You're ready to present! 🎉**
