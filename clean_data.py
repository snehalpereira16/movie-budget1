import pandas as pd
import numpy as np
import json

movies  = pd.read_csv('tmdb_5000_movies.csv')
credits = pd.read_csv('tmdb_5000_credits.csv')

df_raw = movies.merge(credits, left_on='id', right_on='movie_id', how='left')
df_raw = df_raw.drop(columns=['movie_id','title_y'])
df_raw = df_raw.rename(columns={'title_x':'title'})

df = df_raw.copy()

# ─────────────────────────────────────────────────────────────────────────────
# Capture BEFORE stats
# ─────────────────────────────────────────────────────────────────────────────
before = {
    'rows': len(df),
    'missing_homepage': int(df['homepage'].isna().sum()),
    'missing_tagline':  int(df['tagline'].isna().sum()),
    'missing_overview': int(df['overview'].isna().sum()),
    'missing_runtime':  int(df['runtime'].isna().sum()),
    'missing_release':  int(df['release_date'].isna().sum()),
    'budget_zero':      int((df['budget'] == 0).sum()),
    'revenue_zero':     int((df['revenue'] == 0).sum()),
    'budget_tiny':      int(((df['budget'] > 0) & (df['budget'] < 1000)).sum()),
    'revenue_tiny':     int(((df['revenue'] > 0) & (df['revenue'] < 1000)).sum()),
    'runtime_zero':     int((df['runtime'] == 0).sum()),
    'runtime_gt300':    int((df['runtime'].dropna() > 300).sum()),
    'vote_zero_count':  int((df['vote_count'] == 0).sum()),
    'vote_avg_zero':    int((df['vote_average'] == 0).sum()),
    'dup_rows':         int(df.duplicated().sum()),
    'dup_titles':       int(df['title'].duplicated().sum()),
    'status_non_released': int((df['status'] != 'Released').sum()),
}

# ─────────────────────────────────────────────────────────────────────────────
# CLEANING STEPS
# ─────────────────────────────────────────────────────────────────────────────

# 1. Parse release_date to datetime; fill the 1 missing with NaT
df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
df['release_year'] = df['release_date'].dt.year.astype('Int64')

# 2. budget / revenue: replace 0 with NaN (not truly known, not £0)
df['budget']  = df['budget'].replace(0, np.nan)
df['revenue'] = df['revenue'].replace(0, np.nan)

# 3. Tiny budgets/revenues (< $1 000) are almost certainly entered in millions
#    (e.g. $25 means $25 000 000). Multiply by 1 000 000.
mask_tiny_b = (df['budget'].notna()) & (df['budget'] < 1_000)
mask_tiny_r = (df['revenue'].notna()) & (df['revenue'] < 1_000)
tiny_b_count = int(mask_tiny_b.sum())
tiny_r_count = int(mask_tiny_r.sum())
df.loc[mask_tiny_b, 'budget']  = df.loc[mask_tiny_b, 'budget']  * 1_000_000
df.loc[mask_tiny_r, 'revenue'] = df.loc[mask_tiny_r, 'revenue'] * 1_000_000

# 4. runtime == 0  →  replace with NaN
df['runtime'] = df['runtime'].replace(0, np.nan)

# 5. vote_count == 0  →  vote_average is meaningless, set to NaN
df.loc[df['vote_count'] == 0, 'vote_average'] = np.nan

# 6. Rows with vote_count == 0 AND status == 'Released'  →  flag but keep
#    (movies exist but were never rated on TMDB; legitimate to include)

# 7. Missing overview / tagline  →  fill with empty string (not NaN)
df['overview'] = df['overview'].fillna('')
df['tagline']  = df['tagline'].fillna('')

# 8. homepage  →  fill with empty string
df['homepage'] = df['homepage'].fillna('')

# 9. Derive cleaned financial columns used for analysis
df['budget_m']  = df['budget']  / 1_000_000
df['revenue_m'] = df['revenue'] / 1_000_000
df['profit_m']  = df['revenue_m'] - df['budget_m']

# ─────────────────────────────────────────────────────────────────────────────
# Capture AFTER stats
# ─────────────────────────────────────────────────────────────────────────────
after = {
    'rows': len(df),
    'missing_homepage': int(df['homepage'].isna().sum()),
    'missing_tagline':  int(df['tagline'].isna().sum()),
    'missing_overview': int(df['overview'].isna().sum()),
    'missing_runtime':  int(df['runtime'].isna().sum()),
    'missing_release':  int(df['release_date'].isna().sum()),
    'budget_nan':       int(df['budget'].isna().sum()),
    'revenue_nan':      int(df['revenue'].isna().sum()),
    'budget_tiny':      int(((df['budget'].notna()) & (df['budget'] < 1000)).sum()),
    'revenue_tiny':     int(((df['revenue'].notna()) & (df['revenue'] < 1000)).sum()),
    'runtime_nan':      int(df['runtime'].isna().sum()),
    'runtime_zero':     int((df['runtime'] == 0).sum()),
    'vote_avg_nan':     int(df['vote_average'].isna().sum()),
    'dup_rows':         int(df.duplicated(subset=[c for c in df.columns if c not in ['budget_m','revenue_m','profit_m']]).sum()),
}

result = {
    'before': before,
    'after': after,
    'tiny_b_count': tiny_b_count,
    'tiny_r_count': tiny_r_count,
}

with open('cleaning_result.json', 'w') as f:
    json.dump(result, f, indent=2)

print(json.dumps(result, indent=2))
print('\nCleaning done.')
