import pandas as pd
import numpy as np

movies  = pd.read_csv('tmdb_5000_movies.csv')
credits = pd.read_csv('tmdb_5000_credits.csv')

df = movies.merge(credits, left_on='id', right_on='movie_id', how='left')
df = df.drop(columns=['movie_id','title_y'])
df = df.rename(columns={'title_x':'title'})

print('=== SHAPE ===')
print('Rows:', len(df), '  Cols:', len(df.columns))

print()
print('=== MISSING VALUES ===')
mv = df.isnull().sum()
mv_pct = (mv/len(df)*100).round(2)
for col in df.columns:
    if mv[col] > 0:
        print(f'  {col}: {mv[col]} missing ({mv_pct[col]}%)')

print()
print('=== ZERO VALUES (financial) ===')
print('  budget == 0 :', (df['budget'] == 0).sum())
print('  revenue == 0:', (df['revenue'] == 0).sum())

print()
print('=== DUPLICATES ===')
print('  Duplicate rows       :', df.duplicated().sum())
print('  Duplicate movie IDs  :', df['id'].duplicated().sum())
print('  Duplicate titles     :', df['title'].duplicated().sum())

print()
print('=== RUNTIME ===')
print('  runtime < 10 min :', (df['runtime'].dropna() < 10).sum())
print('  runtime > 300 min:', (df['runtime'].dropna() > 300).sum())
print('  runtime == 0     :', (df['runtime'] == 0).sum())
print('  min runtime:', df['runtime'].min(), '  max:', df['runtime'].max())

print()
print('=== VOTE AVERAGE ===')
print('  vote_avg == 0 :', (df['vote_average'] == 0).sum())
print('  vote_avg range:', df['vote_average'].min(), '-', df['vote_average'].max())
print('  vote_count== 0:', (df['vote_count'] == 0).sum())

print()
print('=== BUDGET/REVENUE RANGE ===')
df_b = df[df['budget'] > 0]
df_r = df[df['revenue'] > 0]
print('  budget min (non-zero):', df_b['budget'].min())
print('  budget max           :', df_b['budget'].max())
print('  budget > 1B          :', (df_b['budget'] > 1_000_000_000).sum())
print('  budget > 0 and < 1000:', ((df['budget'] > 0) & (df['budget'] < 1000)).sum())
print('  revenue> 0 and < 1000:', ((df['revenue'] > 0) & (df['revenue'] < 1000)).sum())

print()
print('=== RELEASE DATE ===')
df['release_date_parsed'] = pd.to_datetime(df['release_date'], errors='coerce')
print('  Unparseable dates:', df['release_date_parsed'].isna().sum())
print('  Year range:', df['release_date_parsed'].dt.year.min(), '-', df['release_date_parsed'].dt.year.max())
future_dates = df[df['release_date_parsed'].dt.year > 2017]
print('  After 2017 (future/upcoming):', len(future_dates))

print()
print('=== STATUS VALUES ===')
print(df['status'].value_counts())

print()
print('=== VOTE=0 DETAILS (first 5) ===')
zero_votes = df[df['vote_count'] == 0][['title','vote_average','vote_count','status']]
print('  Count:', len(zero_votes))
print(zero_votes.head(5).to_string())

print()
print('=== BUDGET > 1B (data entry suspicion) ===')
print(df[df['budget'] > 1_000_000_000][['title','budget','revenue']].to_string())
