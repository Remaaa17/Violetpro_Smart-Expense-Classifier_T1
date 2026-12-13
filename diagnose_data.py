"""
Fast diagnosis — accuracy tests only
"""
import pandas as pd, re
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import LabelEncoder

BASE = Path(__file__).parent
df   = pd.read_csv(BASE / "data/raw/universal_dataset.csv", nrows=20000)
le   = LabelEncoder()
y    = le.fit_transform(df['category'])

def clean(text):
    text = str(text).lower()
    text = re.sub(r'\d+', ' ', text)
    text = re.sub(r'[^\w\s\u0600-\u06FF]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()
df['clean'] = df['transaction_description'].apply(clean)

tfidf = TfidfVectorizer(max_features=5000, ngram_range=(1,2))

# Test 1: raw text
X1 = tfidf.fit_transform(df['transaction_description'])
X1tr, X1te, y1tr, y1te = train_test_split(X1, y, test_size=0.2, random_state=42, stratify=y)
lr = LogisticRegression(max_iter=300, random_state=42)
lr.fit(X1tr, y1tr)
print(f"Raw text accuracy        : {accuracy_score(y1te, lr.predict(X1te))*100:.2f}%")

# Test 2: cleaned text
X2 = tfidf.fit_transform(df['clean'])
X2tr, X2te, y2tr, y2te = train_test_split(X2, y, test_size=0.2, random_state=42, stratify=y)
lr2 = LogisticRegression(max_iter=300, random_state=42)
lr2.fit(X2tr, y2tr)
print(f"Cleaned text accuracy    : {accuracy_score(y2te, lr2.predict(X2te))*100:.2f}%")

# Test 3: train English, test Arabic (cross-language generalization)
df_en = df[df['language']=='english'].copy()
df_ar = df[df['language']=='arabic'].copy()
if len(df_en) > 200 and len(df_ar) > 200:
    df_en['clean2'] = df_en['transaction_description'].apply(clean)
    df_ar['clean2'] = df_ar['transaction_description'].apply(clean)
    tfidf3 = TfidfVectorizer(max_features=5000, ngram_range=(1,2))
    X_en   = tfidf3.fit_transform(df_en['clean2'])
    X_ar   = tfidf3.transform(df_ar['clean2'])
    y_en   = le.transform(df_en['category'])
    y_ar   = le.transform(df_ar['category'])
    lr3 = LogisticRegression(max_iter=300, random_state=42)
    lr3.fit(X_en, y_en)
    print(f"Train EN / Test AR acc   : {accuracy_score(y_ar, lr3.predict(X_ar))*100:.2f}%")

# Test 4: top features per class — are category keywords driving it?
feat_names = tfidf.get_feature_names_out()
print("\nTop 5 features per category:")
for idx, cat in enumerate(le.classes_):
    top5 = [feat_names[i] for i in lr2.coef_[idx].argsort()[-5:][::-1]]
    print(f"  {cat[:25]:<25}: {top5}")
