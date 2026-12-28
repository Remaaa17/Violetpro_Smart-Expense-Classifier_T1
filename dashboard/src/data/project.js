// Every number and text of the story. Each block names the file its numbers come from.

export const CATEGORY_COLORS = {
  'Charity & Donations': '#fae162', 'Entertainment & Recreation': '#f9a8d4', 'Financial Services': '#5eead4',
  'Food & Dining': '#fdba74', 'Government & Legal': '#d6c7b8', 'Healthcare & Medical': '#fca5a5',
  Income: '#86efac', 'Shopping & Retail': '#d8b4fe', Transportation: '#93c5fd', 'Utilities & Services': '#bef264'
}

// Real answers of the pipeline (python -m src.predict)
export const heroExamples = [
  { raw: 'uber ride to airprot', fixed: 'uber ride to airport', category: 'Transportation' },
  { raw: 'دفعت 100 جنيه في Starbucks', fixed: 'دفعت 100 جنيه في Starbucks', category: 'Food & Dining' },
  { raw: 'payed electrisity bil', fixed: 'paid electricity bill', category: 'Utilities & Services' },
  { raw: 'ركبت ميكروباص للجامعة', fixed: 'ركبت ميكروباص للجامعة', category: 'Transportation' }
]

// Weekly reports and Git history
export const weeks = [
  { dates: '12 – 20 Nov', title: 'English', sample: 'Netflix monthly subscription',
    did: ['Cleaned and explored the Hugging Face data', 'Trained and compared 12 models', 'First Arabic model, Streamlit demo and Flutter app'],
    result: '98.4% on its own test' },
  { dates: '20 – 27 Nov', title: 'Arabic and mixed', sample: 'دفعت electricity bill الشهر ده',
    did: ['Generated three datasets with both languages', 'Balanced the classes with SMOTE', 'Compared three models side by side in Streamlit'],
    result: '100%: too good to be true' },
  { dates: '28 Nov – 3 Dec', title: 'Harder data', sample: 'دفعتت في Starbucks coffe و croisant الصبح',
    did: ['Added typos and unclear sentences', 'Trained again on 100K harder records', 'Built Gradio demos'],
    result: '83% on noisy data' },
  { dates: '4 – 11 Dec', title: 'API and audit', sample: 'POST /api/v1/predict',
    did: ['Built the FastAPI service', 'Tested all 28 models on 45 handwritten sentences', 'Found that 98% models scored only 35 – 49%'],
    result: 'The problem became clear' },
  { dates: '12 – 16 Dec', title: 'One model', sample: 'ركبت ميكروباص للجامعة',
    did: ['Trained one model for both languages, then again on much more varied data', 'Added the LLMs and voice input', 'New dashboard, phone model and Docker image'],
    result: '95% on new handwritten sentences' }
]

// data/raw, real rows from each file
export const datasets = [
  { name: 'Hugging Face', records: 4501043, language: 'English', use: 'The public dataset. Short shop names, not sentences.',
    rows: [['Cleveland Clinic', 'Healthcare & Medical'], ['Mosque #8004', 'Charity & Donations'], ['Southwest Airlines #4029 Online', 'Transportation'], ["Carl's Jr #6989 - USA", 'Food & Dining']] },
  { name: 'Mixed 1M', records: 1000000, language: 'All', use: 'English, Arabic and mixed together for the first time.',
    rows: [['جبت electronics من Best Buy', 'Shopping & Retail'], ['كباب وكفتة', 'Food & Dining'], ['Toll road payment', 'Transportation'], ['Dell laptop purchase', 'Shopping & Retail']] },
  { name: 'Universal v1', records: 540000, language: 'All', use: 'First dataset with all 10 categories in both languages.',
    rows: [['paid the internet bill of 80 pounds earlier today cash payment', 'Utilities & Services'], ['sold books for 75 AED cash payment last Friday', 'Income'], ['رسوم موعد سفارة بـ ١٥٠ جنيه لـ تصديق وثائق بالبطاقة الأسبوع الماضي', 'Government & Legal']] },
  { name: 'Universal v3', records: 150000, language: 'All', final: true, use: 'More shops and payment styles. 50K of it trains the final model.',
    rows: [['راجعت Post Office #266 400 EGP - الصبح', 'Government & Legal'], ['مطعم الدلتا ٥٠ ريال ماستر كارت', 'Food & Dining'], ['دفعت Round1 175 SAR تطبيق', 'Entertainment & Recreation']] },
  { name: 'Complex 100K', records: 100000, language: 'Mixed', use: 'Typos and unclear sentences, to make the test harder.',
    rows: [['ملأتت benzin من staion امبارح', 'Transportation'], ['دفعت في Zara على winter collection clothes جديدة', 'Shopping & Retail'], ['دفعت subscriptin monthly على service streaming content', 'Entertainment & Recreation']] },
  { name: 'Diverse expenses', records: 54299, language: 'All', final: true, use: '2,600 everyday things said in many ways. It improved the final model the most.',
    rows: [['صرفت 64 على بروستد', 'Food & Dining'], ['شاليه في الساحل', 'Entertainment & Recreation'], ['paid car insurance for my son', 'Financial Services'], ['حجزت تقويم اسنان', 'Healthcare & Medical']] },
  { name: 'Code-switched 50K', records: 50000, language: 'Mixed', use: 'Every model reached 100% on it: the first warning sign.',
    rows: [['جبت breakfast من Dunkin Donuts فيها dozen donuts مع iced coffee', 'Food & Dining'], ['رحت tire shop واشتريت four new tires brand name مع alignment service', 'Transportation']] },
  { name: 'Conversational', records: 50000, language: 'All', final: true, use: 'How people talk about money. Trains the final model.',
    rows: [['caught bus to the airport a while ago', 'Transportation'], ['ساعدت مرضى السرطان امس', 'Charity & Donations'], ['حضرت ايس كريم من dominos', 'Food & Dining'], ['فوائد قبضت بعد الشغل', 'Income']] },
  { name: 'Arabic only', records: 10000, language: 'Arabic', final: true, use: 'Egyptian Arabic. Trains the final model.',
    rows: [['روحت مركز الأشعة', 'Healthcare & Medical'], ['رسوم فاتورة المياه', 'Utilities & Services'], ['رسوم قسط القرض', 'Financial Services']] }
]
export const LANGUAGE_COLORS = { English: '#5b82c6', Arabic: '#10b981', Mixed: '#c084fc', All: '#e8b923' }

// reports/full_dataset_model_comparison_enhanced.csv: name, accuracy %, training seconds
export const models = [
  ['Linear SVM', 98.43, 179], ['Voting (hard)', 98.42, 723], ['Logistic Regression', 98.41, 84], ['Voting (soft)', 98.38, 692],
  ['Naive Bayes', 98.23, 1.3], ['LightGBM', 98.17, 95], ['XGBoost', 98.13, 194], ['Gradient Boosting', 98.11, 13816],
  ['CatBoost', 62.92, 2502], ['Random Forest', 61.0, 55], ['Bagging', 27.74, 584], ['AdaBoost', 22.58, 219]
]

// Complex 100K dataset: share of each class before SMOTE (weekly report, 27 November)
export const classShare = [
  ['Food & Dining', 28], ['Shopping', 22], ['Transportation', 16], ['Entertainment', 13], ['Healthcare', 10], ['Utilities', 8], ['Income', 3]
]

// tests/results/generations.json, "blind": 199 sentences locked before the final model was trained
export const generations = [
  { name: 'English, best of 12', generated: 98.4, handwritten: 27.6 },
  { name: 'Code-switched', generated: 83.2, handwritten: 20.1 },
  { name: 'First universal', generated: 99.9, handwritten: 30.7 },
  { name: 'Conversational', generated: 100, handwritten: 39.7 },
  { name: 'One model', generated: 99.8, handwritten: 64.8 },
  { name: 'Final, varied data', generated: 99.7, handwritten: 95 }
]

// tests/results/stability.json
export const stability = [
  ['94%', '199 new handwritten sentences', 'Average of 5 trainings, never below 94%'],
  ['75%', 'Things it never saw', 'Words hidden from the training on purpose: the hardest test'],
  ['90%', 'One typo in every sentence', 'A letter deleted, doubled or swapped']
]

// Final model on the 199 new handwritten sentences: limit %, answers kept, right answers among them
export const TOTAL = { sentences: 199, mistakes: 10 }
export const confidence = [
  [30, 199, 189], [35, 198, 188], [40, 194, 184], [45, 192, 183], [50, 186, 178], [55, 181, 175], [60, 175, 171], [65, 169, 166],
  [70, 161, 159], [75, 154, 152], [80, 146, 145], [85, 136, 135], [90, 118, 118], [95, 86, 86]
]

export const tryExamples = ['uber ride to airprot', 'دفعت 100 جنيه في Starbucks', 'ركبت ميكروباص للجامعة', 'دفعت 200 للراجل اللي صلح المواسير', 'bought fruits and vegatiables, then uber home']

export const products = [
  ['REST API', 'FastAPI', 'One expense, several in a sentence, or 100 at once.'],
  ['Phone app', 'Flutter', 'The model runs on the phone, with no internet.'],
  ['Web dashboard', 'React', 'This story, with voice input in Arabic and English.'],
  ['Simple demo', 'Streamlit', 'Type an expense, see the category and the scores.'],
  ['One container', 'Docker', 'API and dashboard together, ready for Hugging Face.']
]

export const lessons = [
  ['A perfect score can be a warning', 'Generated tests repeat the training patterns. Handwritten sentences show the truth.'],
  ['Better data beat bigger models', 'Simple models went from 28% to 95% on new sentences, mostly with more varied data.'],
  ['A model should know when it is unsure', 'Below 70% it asks for help, so most of its mistakes can be caught.']
]
