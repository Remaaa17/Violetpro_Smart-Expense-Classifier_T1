# Dashboard

React page with the live demo (text and voice) and the story of the project.

```bash
npm install
npm run dev      # http://localhost:3002, needs the API on port 8000
npm run build    # the API then serves it at /dashboard/
```

| File | Job |
|---|---|
| `src/data/project.js` | Every number and text on the page, with the file it comes from |
| `src/App.jsx` | The nine chapters and the Back / Next bar (arrow keys work too) |
| `src/App.css` | Identity: navy, gold, VioletPro logo, motion |
| `src/components/LivePipeline.jsx` | Live demo: follows one sentence through every step |
| `src/components/RealityCheck.jsx` | The turning point: generated tests against handwritten sentences |
| `src/components/ConfidenceSlider.jsx` | What happens when the 70% limit moves |
| `src/components/VoiceInput.jsx` | Microphone (Web Speech API, Chrome or Edge) |
