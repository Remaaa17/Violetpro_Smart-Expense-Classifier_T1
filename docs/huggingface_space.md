---
title: Smart Expense Classifier
emoji: 💳
colorFrom: indigo
colorTo: yellow
sdk: docker
app_port: 8000
base_path: /dashboard/
pinned: false
license: mit
---

# Smart Expense Classifier

Predicts the category of an expense written in Arabic, English or both.

- Dashboard: `/dashboard/`
- API documentation: `/docs`

The model scores 94% on 199 new handwritten sentences, and 75% on everyday things it never saw. When it is less than 70% sure, an LLM decides.

## Settings

Add these in the Space settings, under "Variables and secrets":

- `GROQ_API_KEY`: turns on the LLM fallback. Without it the app still works.
- `API_KEYS`: leave empty for a public demo, because the dashboard sends no key.
