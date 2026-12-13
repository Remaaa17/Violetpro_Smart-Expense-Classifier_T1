import pandas as pd

print("=== ARABIC ===")
df = pd.read_csv('data/raw/arabic_only_transactions.csv')
print(df[['transaction_description','category']].head(10).to_string())
print(df['category'].value_counts())

print("\n=== CODESWITCHED 100K (first 20) ===")
df2 = pd.read_csv('data/raw/complex_codeswitched_100k.csv', nrows=20)
print(df2[['transaction_description','category']].to_string())
