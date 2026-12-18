import pandas as pd, numpy as np
from scipy import stats as sc

movies  = pd.read_csv('tmdb_5000_movies.csv')
credits = pd.read_csv('tmdb_5000_credits.csv')
df = movies.merge(credits, left_on='id', right_on='movie_id', how='left')
df = df.drop(columns=['movie_id','title_y']).rename(columns={'title_x':'title'})
df['budget']  = df['budget'].replace(0, np.nan)
df['revenue'] = df['revenue'].replace(0, np.nan)
df['runtime'] = df['runtime'].replace(0, np.nan)
df.loc[df['vote_count']==0,'vote_average'] = np.nan

num_cols = ['budget','revenue','runtime','popularity','vote_average','vote_count']
for c in num_cols:
    s = df[c].dropna()
    skew = round(float(s.skew()),3)
    kurt  = round(float(s.kurtosis()),3)
    q1,q3 = s.quantile(.25), s.quantile(.75)
    iqr = q3-q1
    out_low  = int((s < q1-1.5*iqr).sum())
    out_high = int((s > q3+1.5*iqr).sum())
    print(f'{c}  n={len(s)}  mean={s.mean():.2f}  median={s.median():.2f}  std={s.std():.2f}  '
          f'min={s.min():.2f}  max={s.max():.2f}  skew={skew}  kurt={kurt}  '
          f'outliers_low={out_low}  outliers_high={out_high}')
