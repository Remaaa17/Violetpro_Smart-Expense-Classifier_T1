// Everything the dashboard says about the project. Each block names the file its numbers come from.

// Weekly reports and Git history
export const timeline = [
  {
    dates: '12 – 20 Nov', title: 'English model',
    did: ['Explored and cleaned the Hugging Face dataset', 'Trained 12 models on 380K records and tuned the best', 'Arabic dataset and model, first Streamlit app', 'Flutter app and TensorFlow Lite export'],
    result: '98.4% on its own test set'
  },
  {
    dates: '20 – 27 Nov', title: 'Arabic and mixed text',
    did: ['Generated 3 datasets: 1M mixed, 50K and 100K code-switched', 'Balanced the classes with SMOTE', 'Streamlit versions 1 and 2, overfitting checks'],
    result: '100% on easy data: a warning sign'
  },
  {
    dates: '28 Nov – 3 Dec', title: 'Harder, noisier data',
    did: ['Trained on 100K records with typos and unclear cases', 'Compared speed and confidence per language', 'Streamlit version 3 and Gradio demos'],
    result: '83% with Naive Bayes'
  },
  {
    dates: '4 – 11 Dec', title: 'API and model audit',
    did: ['Built the FastAPI service with spelling correction', 'Tested all 28 models on 45 handwritten sentences', 'Postman collection and deployment files'],
    result: 'Audit: 98% models scored only 35 – 49%'
  },
  {
    dates: '12 – 15 Dec', title: 'One universal model',
    did: ['One model for Arabic, English and mixed text', 'LLM fallback, voice input and this dashboard', 'New offline model in the Flutter app, Docker image'],
    result: '88% on 232 handwritten sentences'
  }
]

// data/raw
export const datasets = [
  { name: 'Hugging Face', records: '4.5M', language: 'English', use: 'First English models' },
  { name: 'Arabic only', records: '10K', language: 'Arabic', use: 'Arabic model, final model' },
  { name: 'Mixed', records: '1M', language: 'All three', use: 'Validation models' },
  { name: 'Code-switched', records: '50K', language: 'Mixed', use: 'Showed the 100% problem' },
  { name: 'Complex code-switched', records: '100K', language: 'Mixed', use: 'Typos and unclear cases' },
  { name: 'Universal v1', records: '540K', language: 'All three', use: 'First universal model' },
  { name: 'Universal v3', records: '150K', language: 'All three', use: 'Final model (50K sample)' },
  { name: 'Conversational', records: '50K', language: 'All three', use: 'Final model' }
]

// reports/full_dataset_model_comparison.csv
export const englishModels = [
  ['Linear SVM', 98.43], ['Voting (hard)', 98.42], ['Logistic Regression', 98.41], ['Voting (soft)', 98.38],
  ['Naive Bayes', 98.23], ['LightGBM', 98.17], ['XGBoost', 98.13], ['Gradient Boosting', 98.11],
  ['CatBoost', 62.92], ['Random Forest', 61.0], ['Bagging', 27.74], ['AdaBoost', 22.58]
]

// Generated: models/*/metadata and tests/results. Handwritten: the same 232 sentences for every model
// (python -m tests.compare_generations)
export const generations = [
  {name: 'English, 12-model winner', generated: 98.4, handwritten: 34.5, everyday: 29.0},
  {name: 'Code-switched, Naive Bayes', generated: 83.2, handwritten: 37.5, everyday: 30.0},
  {name: 'First universal model', generated: 99.9, handwritten: 48.7, everyday: 49.0},
  {name: 'Conversational model', generated: 100.0, handwritten: 69.8, everyday: 50.0},
  {name: 'Final model', generated: 99.8, handwritten: 88.8, everyday: 80.0}
]

// tests/results/stability.json
export const stability = {
  handwritten: '88%', typo: '82%', everyday: '78%', whenSure: '97%',
  sure: '175 of 232', caught: '20 of 26'
}

export const apps = [
  { name: 'REST API', tech: 'FastAPI', text: 'One, several or up to 100 expenses per request, with automatic docs.' },
  { name: 'Web dashboard', tech: 'React', text: 'This page: live demo with Arabic and English voice input.' },
  { name: 'Phone app', tech: 'Flutter', text: 'Runs the model on the phone, with no internet.' },
  { name: 'Simple demo', tech: 'Streamlit', text: 'Type an expense and see the category and the scores.' },
  { name: 'Docker image', tech: 'Docker', text: 'API and dashboard together, ready for Hugging Face Spaces.' }
]

export const lessons = [
  { problem: 'Models scored 98 – 100% but failed on real sentences', answer: 'Generated test data repeats the training patterns. I now measure on sentences written by hand.' },
  { problem: 'Every model was tested on different data', answer: 'All models are now compared on the same 232 sentences.' },
  { problem: 'Dialect and typos confused the model', answer: 'It also reads parts of words, so a small change no longer hides the word.' },
  { problem: 'The model can still be wrong', answer: 'It knows when it is unsure. Below 70% confidence, an LLM decides.' }
]
