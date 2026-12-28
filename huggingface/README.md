---
title: Smart Expense Classifier
emoji: 💳
colorFrom: indigo
colorTo: yellow
sdk: gradio
sdk_version: 6.33.1
python_version: "3.12"
app_file: app.py
base_path: /dashboard/
pinned: false
license: mit
short_description: Arabic and English expense classifier
---

# Smart Expense Classifier

Predicts the category of an expense written in Arabic, English or both. VioletPro AI & ML internship, Reem Osama Said.

- `/dashboard/`: the story of the project, live predictions and voice input
- `/demo`: a simple page
- `/docs`: the API

The model scores 94% on 199 new handwritten sentences, and 75% on everyday things it never saw. When it is less than 70% sure, an LLM decides.

## Setting

`GROQ_API_KEY`, a **secret** in Settings > Variables and secrets, turns on the two LLMs. Without it the app still works.
