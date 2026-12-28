# Weekly Intern Report: Reem Osama Said – December 25, 2026

**This Week's Focus:** Smart Expense Classifier – Finished the 6 tasks
planned last week: LLM usage on the server, research on Makkook and on
businesses that classify expenses, a review of my work, new features and
the final deployment.

**Tasks Completed This Week:**

**Task 1 – LLM Usage on the Server**

- **Counter:** every Groq call is counted per day and per model, shown
  at GET /api/v1/usage and written to the server log

- **Measured:** 100 test sentences through the Docker server with both
  LLMs on: gpt-oss-120b 23 calls (13,096 tokens), Qwen 28 calls (6,571
  tokens), 0 refused

- **What it means:** about 0.51 Groq calls per expense, so about 320
  expenses a day on the free plan; most answers take 13 ms, and about
  1.8 s when an LLM is called

- **Accuracy:** 96 of 100 right with the LLMs, 91 with our model alone

- **Safety limit:** the server stops at 90 of Groq’s 100 free daily
  calls per model and then answers without the LLM

**Task 2 – Research: Makkook Startup**

- **What DIOS does:** a decision system that reads a company’s data
  (ERP, machines, Excel), predicts demand, then uses optimization
  solvers to choose the best plan, and a person approves it

- **mini-DIOS:** I built a small version for an example dairy factory
  with free tools (pandas, HiGHS, OR-Tools CP-SAT, FastAPI)

- **Result:** changeover time went from 250 to 110 minutes a week (56%
  less), built in 0.38 seconds; when a line breaks it replans in about
  4.5 seconds

- **Documents:** a research report, a research paper and a step-by-step
  scenario, saved in reports/DIOS_Research

**Task 3 – Businesses Using Expense Classifiers**

- **Found:** 15 businesses and apps that classify expenses, and how each
  one does it

- **Closest to our app:** Floosy; most of them read bank SMS
  automatically, which our app does not do yet

**Task 4 – Review My Implementation**

- **Checked:** the pipeline, the tests, Docker and the Hugging Face
  Space

- **Fixed:** the phone app’s Classify screen now shows only the result
  (no technical steps), and the app starts in release mode

- **Still to update:** the Hugging Face Space runs version 2.4.0; the
  server is now 2.5.0

**Task 5 – New Features**

- **Budgets:** a budget per category, with a warning such as “you will
  pass your Food & Dining budget on Thursday”

- **Can I afford it?:** the phone works out the answer from the user’s
  own expenses; with Online help on, gpt-oss-120b explains it in plain
  words (new endpoint /api/v1/ask, API 2.5.0)

- **Future ideas:** reading bank SMS on Android, mixed Arabic and
  English voice, offline voice, and a Pro plan for the server features

**Task 6 – Finalize Deployment**

- **Ways to run it:** local API, Docker, Hugging Face Space, Streamlit
  demo, phone app and the command line

- **Docker:** rebuilt and running version 2.5.0; the live check passes

- **Phone app:** RUN_APP.bat runs all 49 tests (all pass) and opens the
  app

- **GitHub:** all updates, screenshots of every deployment and the final
  presentation are pushed

**Planned Tasks for Next Week:**

**Task 1 – Final Presentation**

- Present the project on December 28, 2026

**Task 2 – Update the Hugging Face Space**

- Upload version 2.5.0 so the online version also has budgets and “Can I
  afford it?”

**Task 3 – Real Users**

- Test the phone app on a real phone and collect real sentences, with
  consent, to test the model on

**Questions/Support Needed:**

- The free Groq plan allows 100 calls per model per day; a public server
  may need a paid plan

- If I face any other problem, I will reach out.
