# Smart Expense Classifier

Reads an expense written in **Arabic, English or both**, typed or spoken, and predicts one of 10 categories.

`دفعت 100 جنيه في Starbucks` → **Food & Dining**

VioletPro AI & ML internship, 2026 · Reem Osama Said

**Try it live:** https://reemaieng-smart-expense-classifie-ai-intern.hf.space · [Final report](docs/REPORT.md) · [Final presentation](reports/My_AI_internship_at_VioletPro_Final_Presentation.html)

![A live run: our model is unsure, so the LLM corrects the category](docs/screenshots/02_docker_dashboard_live_llm.jpg)

**Built with:** Python, scikit-learn (TF-IDF + Logistic Regression), FastAPI, React, Flutter, Docker, Hugging Face Spaces and Groq LLMs (Qwen for spelling, gpt-oss-120b when our model is unsure).

## Results

| Test | Accuracy |
|---|---|
| 199 new real test sentences, written and locked before the final training | **94%** (never below 94% over 5 retrainings) |
| Everyday things hidden from the training on purpose | **75%** |
| The 199 sentences with one typo in each | 90% |
| When the model is at least 70% sure (4 of 5 sentences) | 99% |

These are averages of five trainings, for our model alone, on sentences that were not generated. On generated test data it scores 99.7%, which is too optimistic.

Expect real users to fall between 75% and 94%: the same AI assistant helped write the test sentences and the training words, so they share vocabulary.

## How it works

```
Text or voice
   -> spelling: our own lists first (known mistakes, then English typos close to an expense word),
                then Qwen (Groq), for words that our lists and our model do not know,
                and for real words that do not fit (always for voice, or when our model is unsure)
   -> cleaning
   -> our model (TF-IDF + Logistic Regression)
        70% sure or more : answer, about 2 ms, no internet
        less than 70%    : the LLM (Groq) decides
                           LLM not available: Arabic, English or mixed model
        not clear        : no category, the user is asked for more details ("paid 200")
```

## Start

Needs Python 3.12+ and Node.js 20+.

```bash
pip install -r requirements.txt
copy .env.example .env        # optional: put your GROQ_API_KEY in it
```

| What | Command | Open |
|---|---|---|
| Dashboard and API (Windows) | `.\START_DEMO.ps1` | http://localhost:3002 |
| API only | `python -m uvicorn api.main:app --port 8000` | http://localhost:8000/docs |
| Streamlit demo | `streamlit run app/streamlit_app.py` | http://localhost:8501 |
| Docker | `docker compose up --build` | http://localhost:8000/dashboard/ |
| Phone app | `RUN_APP.bat` (runs the tests, then the app) | http://localhost:5050 |
| One prediction | `python -m src.predict "Uber ride to airport"` | |

Voice input needs Chrome or Edge.

## Final presentation

The final internship presentation (28 December 2026): open `reports/My_AI_internship_at_VioletPro_Final_Presentation.html` in a browser. Use the arrow keys to move between slides.

## Deployment screenshots

**Docker** (`docker compose up --build`): the dashboard and the API in one container, version 2.5.0.

![Dashboard in Docker](docs/screenshots/01_docker_dashboard.jpg)

A live run in the dashboard: our model is only 36.2% sure, so the LLM corrects the answer to Utilities & Services.

![Live classification with the LLM](docs/screenshots/02_docker_dashboard_live_llm.jpg)

**FastAPI**: every endpoint, documented at `/docs`.

![API docs](docs/screenshots/03_fastapi_docs.jpg)

**Hugging Face Space** (free ZeroGPU): the same dashboard and API, public.
https://reemaieng-smart-expense-classifie-ai-intern.hf.space

![Hugging Face Space](docs/screenshots/04_huggingface_space.jpg)

**Phone app** (Flutter): classifies offline with its own 0.97 MB model, saves expenses, tracks budgets and answers "Can I afford it?".

| Classify | History | Summary | Ask |
|---|---|---|---|
| ![Classify](docs/screenshots/05_phone_app_classify.jpg) | ![History](docs/screenshots/06_phone_app_history.jpg) | ![Summary](docs/screenshots/07_phone_app_summary.jpg) | ![Ask](docs/screenshots/08_phone_app_ask.jpg) |

## Project structure

```
src/                  The classifier: text.py, spelling.py, classifiers.py, llm.py, pipeline.py, predict.py
api/                  REST API (FastAPI)
dashboard/            Web dashboard (React)
flutter_expense_app/  Phone app (Flutter): text and voice, works offline, asks the API when it is not sure
app/                  Streamlit demo
scripts/              Data generation, training, phone model export, Hugging Face deployment
tests/                Tests and the handwritten sentences
models/               The final model and three language models
data/                 Datasets
notebooks/            Experiments 01 to 11, in order
reports/              Charts, weekly reports and the presentation
huggingface/          The page for a free Hugging Face Space
docs/                 Final report
archive/              Earlier versions, kept for history
```

## Train and test

```bash
python -m scripts.generate_diverse_dataset  # after adding words to scripts/expense_lexicon.py
python -m scripts.train_model            # train the final model, under a minute
python -m scripts.export_mobile_model    # then update the phone app's model
python -m pytest tests                   # fast checks
python -m tests.evaluate_stability       # 5 retrainings, typos, unseen data
python -m tests.compare_generations      # all model generations on the same sentences
python -m tests.evaluate_llm             # real effect of the LLM, needs GROQ_API_KEY
```

## Deploy to Hugging Face Spaces

The steps are at the top of `scripts/deploy_hf.py`.
