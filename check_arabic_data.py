import pandas as pd
df = pd.read_csv('data/raw/arabic_only_transactions.csv')
print(df.shape)
print(df.columns.tolist())
print(df.head(15).to_string())
print()
print(df['category'].value_counts())
