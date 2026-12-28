# Smart Expense Classifier: final report

**Reem Osama Said · VioletPro AI & ML internship · 12 November to 16 December 2026**

## 1. Goal

Read a short expense such as "Uber ride to airport" or "دفعت 100 جنيه في Starbucks" and predict one of 10 categories. The task asked for an English model and a simple demo. I also added Arabic, mixed Arabic and English, an API, a web dashboard with voice input and a phone app.

## 2. Data

| Dataset | Records | Language | Used for |
|---|---|---|---|
| Hugging Face transactions | 4.5M | English | First models (380K sample) |
| Arabic only | 10K | Egyptian Arabic | Arabic model, **final model** |
| Mixed / code-switched | 1M, 50K, 100K | Mixed | Experiments with SMOTE, typos and imbalance |
| Universal v1, v3 | 540K, 150K | All three | Universal models. 50K of v3 is in the **final model** |
| Conversational | 50K | All three | **Final model** |
| Diverse expenses | 54K | All three | **Final model**. About 2,600 everyday things, said in many ways |
| Handwritten tests | 232 + 199 | All three | **Testing only, never training** |

Only the Hugging Face data is public. I generated the others with scripts, following its categories. The handwritten tests are 85 conversational sentences, 100 everyday ones (mostly Egyptian) and 53 difficult ones (typos, slang, very short). Six sentences appear in two sets, which leaves 232. The 199 new sentences were written and locked before the final model was trained.

**Cleaning:** lowercase, one form for similar Arabic letters, no diacritics, numbers replaced by one token, duplicates removed. Training and prediction use the same function (`src/text.py`).

## 3. Models

I compared 12 models on the English data. The best were Linear SVM (98.43%) and Logistic Regression (98.41%). CatBoost, Random Forest, Bagging and AdaBoost were far behind (23 to 63%).

The final model is **Logistic Regression** because it is fast, small, easy to explain and gives a probability, which the fallback needs. Its features are TF-IDF of words and of parts of words (2 to 5 letters). Parts of words let it recognise a dialect form or a typo it has not seen.

## 4. Results

A model can look perfect on generated data because the test repeats the patterns of the training. So I compared my main models on the same handwritten sentences. The 199 new ones are the fairest, because the 232 were already used to choose between versions:

| Model | Its own generated test | 199 new | 232 handwritten |
|---|---|---|---|
| English, best of 12 | 98.4% | 27.6% | 34.5% |
| Code-switched, Naive Bayes (7 categories) | 83.2% | 20.1% | 37.5% |
| First universal model | 99.9% | 30.7% | 48.7% |
| Conversational model | 100.0% | 39.7% | 69.8% |
| One model, 15 December | 99.8% | 64.8% | 88.8% |
| **Final model** | 99.7% | **95.0%** | **97.4%** |

**What made the difference:** the older files have many rows but repeat about 500 to 1,200 different words. Changing the algorithm moved the score by 1 to 3 points. Adding varied data raised it from 64.8% to 95.0%.

**Is it stable?** I trained it five times on different 85% samples:

| Test | Average | Change between runs (std) | Lowest |
|---|---|---|---|
| 199 new | 94.4% | ±0.2 | 94.0% |
| 232 handwritten | 97.4% | ±0.0 | 97.4% |
| 199 with one typo in each | 89.9% | ±1.5 | 87.9% |

**Where it is weak:** words it has never seen. When one fifth of the everyday things is hidden from the training, the model gets 75% of them right. Without every training item that shares a word with the 199 sentences, it gets 74% of those sentences right.

## 5. The LLM as a fallback

The model knows when it is unsure. When its confidence is 70% or more (161 of the 199 new sentences) it is right 99% of the time, and 8 of its 10 mistakes are below that line. So:

1. Our model always answers first, in about 2 ms.
2. Only if it is less than 70% sure, an LLM (Groq) chooses the category.
3. If the LLM is not available, the Arabic, English or mixed model gives a second opinion.
4. If the sentence does not say what the money was for ("paid 200"), the app gives no category and asks for more details, in Arabic or English.

A second LLM (Qwen, also on Groq) checks the spelling of words that our lists and our model do not know. For voice input, and when our model is unsure, it also looks for real words that do not fit, because the microphone can write "بعد" when the user said "دفعت". A change is accepted only if the new words are similar and the numbers stay the same.

This keeps most requests fast, free and offline. An LLM answer outside the 10 categories is ignored. `python -m tests.evaluate_llm` measures the gain with a real key.

## 6. What was built

REST API (FastAPI), web dashboard (React) with Arabic and English voice input, phone app (Flutter) with text and voice, which runs the model offline and asks the API for help when it is not sure, Streamlit demo, and a Docker image ready for Hugging Face Spaces.

## 7. Conclusions and limits

- Accuracy on new sentences rose from 27.6% to 95.0%, mostly by making the data more varied, not by using a bigger model.
- An AI assistant helped write both the new test sentences and the training words, so they share vocabulary. Real users will probably give a result between 75% and 94%.
- **Next step:** collect real sentences with the user's agreement, test on them first, then add them to the training data.
