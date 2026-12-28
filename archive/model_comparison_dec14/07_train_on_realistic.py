"""
Train models on the REALISTIC conversational dataset and test on
the same 85 real-world queries from 05_realworld_test.py

Comparison: v3 (merchant-style) vs realistic (conversational)
"""

import time, joblib, json, re
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, classification_report

try:
    from lightgbm import LGBMClassifier
    LGBM_OK = True
except ImportError:
    LGBM_OK = False

BASE_DIR    = Path(__file__).parent.parent
DATA_PATH   = BASE_DIR / "data" / "raw" / "realistic_conversational_dataset.csv"
OUT_DIR     = Path(__file__).parent / "trained" / "realistic"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PREP_DIR = Path(__file__).parent / "prepared" / "realistic"
PREP_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42


def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"[ؤئ]", "ء", text)
    text = re.sub(r"[\u064B-\u065F]", "", text)
    text = re.sub(r"ة", "ه", text)
    text = re.sub(r"\d+", "", text)
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[^\w\s\u0600-\u06FF]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


print("="*70)
print("TRAIN ON REALISTIC CONVERSATIONAL DATASET")
print("="*70)

# Load
df = pd.read_csv(DATA_PATH)
print(f"Loaded: {len(df):,} samples")
print(f"Categories: {df['category'].nunique()}")

# Clean
df["clean"] = df["transaction_description"].apply(clean_text)
df = df[df["clean"].str.len() > 1].reset_index(drop=True)
print(f"Cleaned: {len(df):,} samples")

# Encode
le = LabelEncoder()
y  = le.fit_transform(df["category"])
X  = df["clean"].values

# Split 70/15/15
X_tr, X_tmp, y_tr, y_tmp = train_test_split(X, y, test_size=0.30, random_state=RANDOM_STATE, stratify=y)
X_val, X_te, y_val, y_te = train_test_split(X_tmp, y_tmp, test_size=0.50, random_state=RANDOM_STATE, stratify=y_tmp)

print(f"Train: {len(X_tr):,}  Val: {len(X_val):,}  Test: {len(X_te):,}")

# TF-IDF
tfidf = TfidfVectorizer(max_features=6000, ngram_range=(1,2), min_df=3, max_df=0.90, sublinear_tf=True)
X_tr_tfidf  = tfidf.fit_transform(X_tr)
X_val_tfidf = tfidf.transform(X_val)
X_te_tfidf  = tfidf.transform(X_te)

print(f"TF-IDF: {X_tr_tfidf.shape[1]:,} features")

# Save preprocessed data
joblib.dump(tfidf, PREP_DIR / "tfidf.pkl")
joblib.dump(le,    PREP_DIR / "label_encoder.pkl")

# Train Logistic Regression
print("\nTraining Logistic Regression...")
t0 = time.time()
lr = LogisticRegression(C=1.0, penalty="l2", max_iter=1000, random_state=RANDOM_STATE, n_jobs=-1, class_weight="balanced")
lr.fit(X_tr_tfidf, y_tr)
lr_time = round(time.time() - t0, 2)

lr_tr  = round(accuracy_score(y_tr,  lr.predict(X_tr_tfidf))  * 100, 2)
lr_val = round(accuracy_score(y_val, lr.predict(X_val_tfidf)) * 100, 2)
lr_te  = round(accuracy_score(y_te,  lr.predict(X_te_tfidf))  * 100, 2)
lr_f1  = round(f1_score(y_te, lr.predict(X_te_tfidf), average="macro") * 100, 2)
print(f"  LR: train={lr_tr}%  val={lr_val}%  test={lr_te}%  macro_f1={lr_f1}%  ({lr_time}s)")
joblib.dump(lr, OUT_DIR / "logistic_regression.pkl")

# Train LightGBM
if LGBM_OK:
    print("\nTraining LightGBM...")
    t0 = time.time()
    lgbm = LGBMClassifier(n_estimators=150, learning_rate=0.1, num_leaves=31,
                          min_child_samples=20, reg_alpha=0.1, reg_lambda=0.1,
                          subsample=0.8, colsample_bytree=0.8, random_state=RANDOM_STATE,
                          n_jobs=-1, verbose=-1, class_weight="balanced")
    lgbm.fit(X_tr_tfidf, y_tr)
    lgbm_time = round(time.time() - t0, 2)
    
    lgbm_tr  = round(accuracy_score(y_tr,  lgbm.predict(X_tr_tfidf))  * 100, 2)
    lgbm_val = round(accuracy_score(y_val, lgbm.predict(X_val_tfidf)) * 100, 2)
    lgbm_te  = round(accuracy_score(y_te,  lgbm.predict(X_te_tfidf))  * 100, 2)
    lgbm_f1  = round(f1_score(y_te, lgbm.predict(X_te_tfidf), average="macro") * 100, 2)
    print(f"  LGBM: train={lgbm_tr}%  val={lgbm_val}%  test={lgbm_te}%  macro_f1={lgbm_f1}%  ({lgbm_time}s)")
    joblib.dump(lgbm, OUT_DIR / "lightgbm.pkl")

print("\n" + "="*70)
print("TESTING ON 85 REAL-WORLD QUERIES")
print("="*70)

# Load the same 85 queries from 05_realworld_test.py  
QUERIES = [
    ("grabbed coffee this morning", "Food & Dining", "english", "short"),
    ("paid my water bill", "Utilities & Services", "english", "short"),
    ("bought groceries today", "Food & Dining", "english", "short"),
    ("doctor checkup", "Healthcare & Medical", "english", "short"),
    ("filled up gas", "Transportation", "english", "short"),
    ("Netflix monthly fee", "Entertainment & Recreation", "english", "short"),
    ("sent money to family", "Financial Services", "english", "short"),
    ("new shirt from mall", "Shopping & Retail", "english", "short"),
    ("parking ticket fine", "Government & Legal", "english", "short"),
    ("mosque donation box", "Charity & Donations", "english", "short"),
    ("went to starbucks with friends after work", "Food & Dining", "english", "medium"),
    ("electricity bill came higher this month unfortunately", "Utilities & Services", "english", "medium"),
    ("bought vegetables and chicken from the supermarket", "Food & Dining", "english", "medium"),
    ("annual health checkup at the clinic today", "Healthcare & Medical", "english", "medium"),
    ("took uber to airport early morning", "Transportation", "english", "medium"),
    ("spotify premium subscription just renewed again", "Entertainment & Recreation", "english", "medium"),
    ("transferred some cash to my savings account", "Financial Services", "english", "medium"),
    ("got new shoes and jacket from mall", "Shopping & Retail", "english", "medium"),
    ("paid the speeding ticket from last week", "Government & Legal", "english", "medium"),
    ("monthly donation to local charity as usual", "Charity & Donations", "english", "medium"),
    ("bought lunch at that new burger place downtown", "Food & Dining", "english", "medium"),
    ("phone bill payment for this month is done", "Utilities & Services", "english", "medium"),
    ("dentist appointment for cleaning my teeth", "Healthcare & Medical", "english", "medium"),
    ("bus fare to work and back home", "Transportation", "english", "medium"),
    ("renewed my gym membership for another year", "Entertainment & Recreation", "english", "medium"),
    ("i went to the restaurant with my family yesterday evening and we ordered pizza burgers and drinks it was expensive but delicious", "Food & Dining", "english", "long"),
    ("the internet bill arrived today and its higher than last month because we upgraded to faster speed", "Utilities & Services", "english", "long"),
    ("i did my monthly grocery shopping at carrefour and bought rice chicken vegetables fruits milk and cleaning supplies", "Food & Dining", "english", "long"),
    ("i had an appointment with the specialist doctor for my back pain and he prescribed some medicine and physiotherapy", "Healthcare & Medical", "english", "long"),
    ("i took a taxi to the meeting because my car broke down and i was running late so i had no choice", "Transportation", "english", "long"),
    ("i bought tickets for the concert next month online and also paid for parking reservation in advance", "Entertainment & Recreation", "english", "long"),
    ("i withdrew cash from the atm because i needed to pay someone who doesnt accept card payments", "Financial Services", "english", "long"),
    ("i went shopping for new clothes and ended up buying two shirts three pairs of socks and a belt from the sale section", "Shopping & Retail", "english", "long"),
    ("i finally paid the traffic violation fine that i had been postponing for weeks now its settled", "Government & Legal", "english", "long"),
    ("i donated to the charity fundraiser campaign at work because they are helping families affected by floods", "Charity & Donations", "english", "long"),
    ("شريت قهوة الصبح", "Food & Dining", "arabic", "short"),
    ("دفعت فاتورة الكهرباء", "Utilities & Services", "arabic", "short"),
    ("رحت السوبرماركت", "Food & Dining", "arabic", "short"),
    ("موعد عند الدكتور", "Healthcare & Medical", "arabic", "short"),
    ("عبيت بنزين", "Transportation", "arabic", "short"),
    ("اشتراك نتفلكس", "Entertainment & Recreation", "arabic", "short"),
    ("حولت فلوس", "Financial Services", "arabic", "short"),
    ("شريت بلوزة جديدة", "Shopping & Retail", "arabic", "short"),
    ("غرامة مخالفة", "Government & Legal", "arabic", "short"),
    ("تبرعت للجمعية", "Charity & Donations", "arabic", "short"),
    ("رحت مطعم نانا مع العيلة وطلبنا برجر وبطاطس", "Food & Dining", "arabic", "medium"),
    ("فاتورة الماي جات اليوم والحمدلله مو غالية", "Utilities & Services", "arabic", "medium"),
    ("شريت خضار ولحم من السوق المركزي", "Food & Dining", "arabic", "medium"),
    ("رحت المستشفى عشان الكشف الدوري السنوي", "Healthcare & Medical", "arabic", "medium"),
    ("ركبت تاكسي للمطار الساعة خمس الفجر", "Transportation", "arabic", "medium"),
    ("جددت اشتراك سبوتفاي الشهر هذا", "Entertainment & Recreation", "arabic", "medium"),
    ("حولت مبلغ لحساب التوفير حقي", "Financial Services", "arabic", "medium"),
    ("شريت حذاء وجاكيت من المول", "Shopping & Retail", "arabic", "medium"),
    ("دفعت مخالفة السرعة اللي من الاسبوع الماضي", "Government & Legal", "arabic", "medium"),
    ("التبرع الشهري للجمعية الخيرية", "Charity & Donations", "arabic", "medium"),
    ("طلبت غداء من مطعم التوصيل", "Food & Dining", "arabic", "medium"),
    ("سددت فاتورة الجوال الشهرية", "Utilities & Services", "arabic", "medium"),
    ("موعد مع دكتور الاسنان للتنظيف", "Healthcare & Medical", "arabic", "medium"),
    ("أجرة الباص رايح جاي من الشغل", "Transportation", "arabic", "medium"),
    ("جددت عضوية النادي الرياضي سنة كاملة", "Entertainment & Recreation", "arabic", "medium"),
    ("رحت المطعم امس مع الاهل وطلبنا بيتزا وباستا ومشروبات وحلى وكان الحساب غالي بس كان طعمه ممتاز", "Food & Dining", "arabic", "long"),
    ("فاتورة الانترنت جات اليوم واكتشفت انها اغلى من الشهر الماضي لان رفعنا سرعة الباقة", "Utilities & Services", "arabic", "long"),
    ("سويت تسوق شهري كبير من كارفور وشريت رز دجاج خضار فواكه حليب ومستلزمات تنظيف كثيرة", "Food & Dining", "arabic", "long"),
    ("رحت للدكتور المختص عشان الام الظهر اللي عندي ووصف لي علاج وجلسات علاج طبيعي", "Healthcare & Medical", "arabic", "long"),
    ("ركبت تاكسي للاجتماع لان سيارتي خربانة وكنت متأخر وما كان عندي خيار ثاني", "Transportation", "arabic", "long"),
    ("شريت تذاكر الحفلة الموسيقية الشهر الجاي من النت وكمان دفعت حجز موقف سيارة مقدما", "Entertainment & Recreation", "arabic", "long"),
    ("سحبت كاش من الصراف الالي لان كان لازم ادفع لشخص ما يقبل بطاقة ائتمان", "Financial Services", "arabic", "long"),
    ("رحت اتسوق ملابس جديدة واخذت قميصين وثلاث شرابات وحزام من قسم التخفيضات", "Shopping & Retail", "arabic", "long"),
    ("اخيرا دفعت غرامة المخالفة المرورية اللي كنت اأجلها من اسابيع والحمدلله خلصت", "Government & Legal", "arabic", "long"),
    ("تبرعت لحملة جمع التبرعات في الشغل لانهم يساعدون عائلات متضررة من السيول", "Charity & Donations", "arabic", "long"),
    ("اكلت في KFC اليوم", "Food & Dining", "mixed", "short"),
    ("دفعت Netflix subscription", "Entertainment & Recreation", "mixed", "short"),
    ("رحت Doctor للكشف", "Healthcare & Medical", "mixed", "short"),
    ("شريت من Amazon", "Shopping & Retail", "mixed", "short"),
    ("ركبت Uber للمول", "Transportation", "mixed", "short"),
    ("رحت Starbucks مع صاحبي وشربنا قهوة", "Food & Dining", "mixed", "medium"),
    ("دفعت electricity bill من تطبيق البنك", "Utilities & Services", "mixed", "medium"),
    ("رحت Pharmacy وشريت medicine للبرد", "Healthcare & Medical", "mixed", "medium"),
    ("حولت money لحساب savings الخاص بي", "Financial Services", "mixed", "medium"),
    ("شريت shoes جديدة من Nike store", "Shopping & Retail", "mixed", "medium"),
    ("رحت McDonald's مع الاولاد وطلبنا happy meal وchicken nuggets وفرنش فرايز وكان الحساب تقريبا مية ريال", "Food & Dining", "mixed", "long"),
    ("دفعت internet bill اليوم من موقع stc وكانت الفاتورة اغلى شوي من الشهر الماضي", "Utilities & Services", "mixed", "long"),
    ("رحت Hospital لان كان عندي موعد مع specialist doctor عشان الام الركبة والمفاصل", "Healthcare & Medical", "mixed", "long"),
    ("ركبت Careem من البيت للoffice الصبح لان سيارتي كانت عند الwarsha للصيانة", "Transportation", "mixed", "long"),
    ("شريت clothes جديدة من Zara في المول واخذت shirt وpants وjacket من التخفيضات", "Shopping & Retail", "mixed", "long"),
]

results_lr = []
results_lgbm = []

for query, true_cat, lang, length in QUERIES:
    clean = clean_text(query)
    X     = tfidf.transform([clean])
    
    # LR
    pred_lr_idx = lr.predict(X)[0]
    pred_lr_cat = le.inverse_transform([pred_lr_idx])[0]
    correct_lr  = pred_lr_cat == true_cat
    results_lr.append(correct_lr)
    
    # LGBM
    if LGBM_OK:
        pred_lgbm_idx = lgbm.predict(X)[0]
        pred_lgbm_cat = le.inverse_transform([pred_lgbm_idx])[0]
        correct_lgbm  = pred_lgbm_cat == true_cat
        results_lgbm.append(correct_lgbm)

lr_realworld   = round(sum(results_lr) / len(results_lr) * 100, 2) if results_lr else 0
lgbm_realworld = round(sum(results_lgbm) / len(results_lgbm) * 100, 2) if results_lgbm else 0

print(f"\nLogistic Regression on real-world queries: {lr_realworld}% ({sum(results_lr)}/85)")
if LGBM_OK:
    print(f"LightGBM on real-world queries:           {lgbm_realworld}% ({sum(results_lgbm)}/85)")

print("\n" + "="*70)
print("COMPARISON: v3 (merchant-style) vs realistic (conversational)")
print("="*70)
print(f"{'Model':<25} {'Test Acc':>10} {'Macro F1':>10} {'Real-World':>12}")
print("-"*70)
print(f"{'v3 LightGBM':<25} {'99.88%':>10} {'99.89%':>10} {'54.12%':>12}")
print(f"{'Realistic LR':<25} {f'{lr_te}%':>10} {f'{lr_f1}%':>10} {f'{lr_realworld}%':>12}")
if LGBM_OK:
    print(f"{'Realistic LGBM':<25} {f'{lgbm_te}%':>10} {f'{lgbm_f1}%':>10} {f'{lgbm_realworld}%':>12}")
print("="*70)

# Save results
with open(OUT_DIR / "results.json", "w") as f:
    json.dump({
        "lr_test_acc": lr_te,
        "lr_macro_f1": lr_f1,
        "lr_realworld": lr_realworld,
        "lgbm_test_acc": lgbm_te if LGBM_OK else None,
        "lgbm_macro_f1": lgbm_f1 if LGBM_OK else None,
        "lgbm_realworld": lgbm_realworld if LGBM_OK else None,
    }, f, indent=2)

print("\nModels saved to tests/trained/realistic/")
print("Done.")
