import '../app_theme.dart';

// The same numbers as dashboard/src/data/project.js

const weeks = [
  (
    dates: '12 – 20 Nov',
    title: 'English',
    text:
        '12 models on the Hugging Face data, the first Arabic model and '
        'the first demo.',
    result: '98.4% on its own test',
  ),
  (
    dates: '20 – 27 Nov',
    title: 'Arabic and mixed',
    text: 'Three generated datasets with both languages, balanced with SMOTE.',
    result: '100%: too good to be true',
  ),
  (
    dates: '28 Nov – 3 Dec',
    title: 'Harder data',
    text: '100K records with typos and unclear sentences.',
    result: '83% on noisy data',
  ),
  (
    dates: '4 – 11 Dec',
    title: 'API and audit',
    text:
        'The FastAPI service, and a test of all 28 models on 45 handwritten '
        'sentences.',
    result: '98% models scored only 35 – 49%',
  ),
  (
    dates: '12 – 16 Dec',
    title: 'One model',
    text:
        'One model for both languages, an LLM fallback, voice input and '
        'this app.',
    result: '95% on new handwritten sentences',
  ),
];

/// Bar length uses a log scale, so the small datasets are still visible.
const datasets = [
  (
    name: 'Hugging Face',
    records: '4.5M',
    bar: 1.0,
    color: Brand.blue,
    row: 'Cleveland Clinic',
    category: 'Healthcare & Medical',
  ),
  (
    name: 'Mixed 1M',
    records: '1M',
    bar: 0.82,
    color: Brand.gold,
    row: 'جبت electronics من Best Buy',
    category: 'Shopping & Retail',
  ),
  (
    name: 'Universal v1',
    records: '540K',
    bar: 0.75,
    color: Brand.gold,
    row: 'sold books for 75 AED cash payment last Friday',
    category: 'Income',
  ),
  (
    name: 'Universal v3',
    records: '150K',
    bar: 0.6,
    color: Brand.gold,
    row: 'مطعم الدلتا ٥٠ ريال ماستر كارت',
    category: 'Food & Dining',
  ),
  (
    name: 'Complex 100K',
    records: '100K',
    bar: 0.55,
    color: Brand.purple,
    row: 'ملأتت benzin من staion امبارح',
    category: 'Transportation',
  ),
  (
    name: 'Diverse',
    records: '54K',
    bar: 0.48,
    color: Brand.gold,
    row: 'حجزت تقويم اسنان',
    category: 'Healthcare & Medical',
  ),
  (
    name: 'Conversational',
    records: '50K',
    bar: 0.47,
    color: Brand.gold,
    row: 'caught bus to the airport a while ago',
    category: 'Transportation',
  ),
  (
    name: 'Code-switched',
    records: '50K',
    bar: 0.47,
    color: Brand.purple,
    row: 'جبت breakfast من Dunkin Donuts',
    category: 'Food & Dining',
  ),
  (
    name: 'Arabic only',
    records: '10K',
    bar: 0.27,
    color: Brand.green,
    row: 'رسوم فاتورة المياه',
    category: 'Utilities & Services',
  ),
];

const models = [
  ('Linear SVM', 98.43),
  ('Voting (hard)', 98.42),
  ('Logistic Regression', 98.41),
  ('Voting (soft)', 98.38),
  ('Naive Bayes', 98.23),
  ('LightGBM', 98.17),
  ('XGBoost', 98.13),
  ('Gradient Boosting', 98.11),
  ('CatBoost', 62.92),
  ('Random Forest', 61.0),
  ('Bagging', 27.74),
  ('AdaBoost', 22.58),
];

const generations = [
  (name: 'English, best of 12', generated: 98.4, handwritten: 27.6),
  (name: 'Code-switched', generated: 83.2, handwritten: 20.1),
  (name: 'First universal', generated: 99.9, handwritten: 30.7),
  (name: 'Conversational', generated: 100.0, handwritten: 39.7),
  (name: 'One model', generated: 99.8, handwritten: 64.8),
  (name: 'Final model', generated: 99.7, handwritten: 95.0),
];

/// Final model, 199 new handwritten sentences, 10 mistakes in total.
/// Limit %, sentences it answers alone, right answers among them.
const confidence = [
  (30, 199, 189),
  (40, 194, 184),
  (50, 186, 178),
  (60, 175, 171),
  (70, 161, 159),
  (80, 146, 145),
  (90, 118, 118),
];

const lessons = [
  (
    'A perfect score can be a warning',
    'Generated tests repeat the training patterns. Handwritten sentences '
        'show the truth.',
  ),
  (
    'Better data beat bigger models',
    'Simple models went from 28% to 95% on new sentences, mostly with more '
        'varied data.',
  ),
  (
    'A model should know when it is unsure',
    'Below 70% it asks for help, so most of its mistakes can be caught.',
  ),
];
