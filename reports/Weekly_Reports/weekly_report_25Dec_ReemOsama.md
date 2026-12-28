# Weekly Intern Report: Reem Osama Said — December 25, 2026
**Project:** Smart Expense Classifier
**Report Period:** December 19 – December 25, 2026
**Status:** Draft — updated during the week

---

## This Week's Focus
The 6 tasks planned in the December 18 report: LLM usage on the server, research (Makkook and businesses using expense classifiers), a review of my implementation, future features, and finalizing deployment.

---

## Tasks This Week

### Task 1 — LLM Usage on the Server
- Goal: measure how many calls the two Groq models (qwen/qwen3.8-27b for spelling, openai/gpt-oss-120b for low-confidence categories) get per day once deployed, and compare with the Groq limits
- Status: In progress (first measurement done)
- Already in the API: every Groq call is counted per day and model, shown at `GET /api/v1/usage` and written to the server log as an `LLM_CALL` line
- New script: `python -m tests.measure_llm_calls` counts the calls offline with a fake Groq client (no quota used), on all 431 handwritten sentences with the LLM on

| Input | Qwen calls / 100 requests | gpt-oss calls / 100 requests |
|---|---|---|
| Typed | 41 | 23 |
| Voice | 129 | 23 |

- Groq limits from the rate-limits page (Dec 20), the same for both models: 10 requests/minute, 100 requests/day, 8K tokens/minute, 200K tokens/day. The page does not clearly say whether these are the Free or the Developer plan, so I still need to check our account's Limits page
- What this means with 100 requests/day per model:
  - Typed: Qwen runs out first, after about **240 requests a day** (gpt-oss after about 440)
  - Voice: Qwen runs out after about **75 requests a day**
  - Per minute: about 7 voice requests or 24 typed requests before the 10/minute limit
- When a limit is reached the app keeps working: Groq answers 429, and our lists and language models answer instead
- Still to do: check our account's real limits, count tokens per call (for the 8K/minute limit), and decide if the server needs a paid plan

### Task 2 — Research: Makkook Startup
- Goal: study what Makkook does and how ideas like it apply to our project
- Status: Not started

### Task 3 — Businesses Using Expense Classifiers
- Goal: find companies and apps that classify expenses like our project, and how they do it
- Status: Not started

### Task 4 — Review My Implementation
- Goal: check which parts of the project need improvement or updates
- Status: Review done (Dec 20); problems 1, 2 (daily budget) and 3 fixed the same day, 54 tests pass
- Checked: the API, the pipeline, the LLM code, the tests, Docker, the Hugging Face Space, the dashboard and the phone app
- Tests: all 53 pass (`python -m pytest tests/test_project.py`, 87 s)

**What is good**
- Small, clear code: about 1,700 lines of Python in `api/` and `src/`
- No secret in git: `.env` is ignored, and no Groq key is in the history
- The Groq key stays on the server; the dashboard and the phone app only call our API
- If Groq fails or is slow, the app still answers (our lists and the language models)

**Needs fixing — high priority**

| # | Problem | Why it matters | Fix |
|---|---|---|---|
| 1 | The newest code is not in git: `src/llm.py`, `classifiers.py`, `text.py`, `spelling.py`, `usage.py` and `tests/test_project.py` are new files that were never committed (364 changed files in total) | GitHub still has the old version. A lost laptop would lose a week of work | Check the changes and commit them |
| 2 | Nothing protects the Groq quota on the public Space: the API is open, and the dashboard, the phone app and the Gradio page always ask for the LLM | Anyone can use the 100 calls a day (see Task 1), and then nobody gets LLM help | A daily LLM budget on the server (stop calling Groq a little before the limit), and a limit per user |
| 3 | `/predict/batch` with `use_llm` has no limit: 100 expenses can make up to 200 Groq calls, one after another | One request can use 2 days of quota and take minutes | The same limit as `/predict/multi` (LLM for 10 expenses at most) |

**Fixed on Dec 20**
- Problem 1: all the work is committed (`28303fb`, 432 files) on the branch `feat/phone-app-dashboard-parity`. Still to do: push it to GitHub
- Problem 2: a daily budget per Groq model, `GROQ_DAILY_LIMIT` (default 90 of the 100 calls Groq allows). Past it the server does not call Groq and answers with our own models, as when Groq is down. `/api/v1/usage` shows the limit and the calls it stopped (`over_budget`). Still to do: a limit per user, so one person cannot use the whole budget
- Problem 3: `/predict/batch` uses the LLM only for 10 transactions or fewer, the same rule as `/predict/multi`
- 2 new tests check both fixes

**Needs fixing — medium**

| # | Problem | Fix |
|---|---|---|
| 4 | The call counts at `/api/v1/usage` are kept in memory, so they restart when the free Space sleeps | Enough for now; read the `LLM_CALL` log lines for history |
| 5 | The phone app has its own copy of the text cleaning (`normalize`); nothing checks that both copies give the same result | A shared list of test sentences that both the Python and the Dart tests use |
| 6 | pytest is not installed in the default Python | Write in the README: `pip install -r requirements.txt` before running the tests |

**Clean-up**
- Files from another project in `reports/` (3 "Kraken vs Bybit" files) and old logs in the main folder (`check_live.log`, `docker_update.log`)
- `GROQ_API_KEY` is still not set as a secret on the Space
- The phone app still needs a test on a real phone

### Task 5 — Future Features
- Goal: list features we can add to the project in the future
- Status: Not started

### Task 6 — Finalize Deployment
- Goal: finish and document every way to run the project: local, Docker, Hugging Face Space and the phone app
- Status: In progress
- **Hugging Face Space deploy command** (builds the dashboard, prepares `huggingface/upload` and uploads it to the Space):

```powershell
python -m scripts.deploy_hf ReemAiEng/Smart-Expense-Classifie_Ai_intern
```

- Space: huggingface.co/spaces/ReemAiEng/Smart-Expense-Classifie_Ai_intern
- Before running: `pip install huggingface_hub` and `hf auth login` with a token that has write access
- Still to do: add `GROQ_API_KEY` as a secret in the Space (Settings > Variables and secrets), so the LLM help also works online

---

## Planned Tasks for Next Week
_To be filled at the end of the week._

## Questions/Support Needed
_To be filled at the end of the week._
