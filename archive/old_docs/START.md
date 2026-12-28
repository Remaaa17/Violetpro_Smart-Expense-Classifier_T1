# Quick Start Guide

## Setup

### 1. Install Dependencies (One Time)

```bash
cd dashboard
npm install
```

**Note:** Installation may take 2-3 minutes. If it hangs, press Ctrl+C and retry.

### 2. Start Backend API

Open a **new terminal** and run:

```bash
cd Smart-Expense-Classifier
python -m uvicorn api.main:app --reload --port 8000
```

**Check API is running:** http://localhost:8000/health

### 3. Start Dashboard

In another terminal:

```bash
cd dashboard
npm run dev
```

**Dashboard will open at:** http://localhost:3002

## Usage

### Voice Input

1. Click the **blue microphone button**
2. Allow microphone access when prompted
3. Speak your transaction (Arabic or English)
4. Text appears automatically
5. Click **green send button** to classify

### Text Input

1. Type transaction in the input field
2. Click send or press Enter

### Try Examples

Click any example button to populate the input field instantly.

## Troubleshooting

**npm install hangs:**
- Press Ctrl+C
- Delete `node_modules` folder
- Run `npm install` again

**Voice not working:**
- Use Chrome or Edge browser
- Grant microphone permission in browser settings
- Must use localhost or HTTPS

**API not connecting:**
- Check backend is running: http://localhost:8000/health
- Check ports: Backend (8000), Dashboard (3002)

**Model not found:**
- Check `models/production/` directory exists
- Run training scripts to generate models

## File Structure Created

```
dashboard/
├── src/
│   ├── components/
│   │   ├── ClassifierCard.jsx   ← Main interface
│   │   ├── VoiceInput.jsx       ← Voice recognition
│   │   └── StatsPanel.jsx       ← Stats display
│   ├── services/
│   │   └── api.js               ← API calls
│   ├── App.jsx                  ← Root component
│   ├── App.css                  ← Styling
│   └── main.jsx                 ← Entry point
├── package.json                 ← Dependencies
├── vite.config.js               ← Build config
└── index.html                   ← HTML template
```

## Next Steps

1. Test voice input with different languages
2. Try spelling correction feature
3. Check confidence scores
4. Test on mobile device
5. Prepare demo for presentation

## Demo Script for Presentation

**Step 1:** Show stats panel
- Model status: Online
- Accuracy: 98.4%
- Languages: AR/EN/Mixed

**Step 2:** Text classification
- Type: "دفعت 100 جنيه في Starbucks"
- Click Send
- Show result: Food category, confidence score

**Step 3:** Voice classification
- Click microphone
- Say: "Paid for electricity bill"
- Shows live transcription
- Click Send
- Show result: Utilities category

**Step 4:** Show features
- Multi-language support
- Spelling correction
- Alternative categories
- Response time < 1ms

Total demo time: 3-5 minutes
