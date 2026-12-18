import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import json, ast, base64, io, warnings
warnings.filterwarnings('ignore')

sns.set_theme(style='whitegrid', palette='muted')
plt.rcParams.update({'figure.dpi': 130, 'font.family': 'DejaVu Sans'})

# ── helpers ──────────────────────────────────────────────────────────────────
def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    b64 = base64.b64encode(buf.read()).decode()
    plt.close(fig)
    return b64

def safe_parse(val):
    try:
        return ast.literal_eval(val)
    except Exception:
        return []

def extract_names(val, key='name', n=None):
    items = safe_parse(val)
    names = [x[key] for x in items if key in x]
    return names[:n] if n else names

# ── load ──────────────────────────────────────────────────────────────────────
movies  = pd.read_csv('tmdb_5000_movies.csv')
credits = pd.read_csv('tmdb_5000_credits.csv')

# ── clean ─────────────────────────────────────────────────────────────────────
# merge
df = movies.merge(credits, left_on='id', right_on='movie_id', how='left')
df.drop(columns=['movie_id', 'title_y'], inplace=True)
df.rename(columns={'title_x': 'title'}, inplace=True)

# drop zero-budget / zero-revenue rows for financial analysis
df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
df['release_year'] = df['release_date'].dt.year

df['budget_clean']  = pd.to_numeric(df['budget'], errors='coerce').replace(0, float('nan'))
df['revenue_clean'] = pd.to_numeric(df['revenue'], errors='coerce').replace(0, float('nan'))
df['profit']        = df['revenue_clean'] - df['budget_clean']
df['roi']           = (df['profit'] / df['budget_clean']) * 100

# genres list
df['genres_list'] = df['genres'].apply(lambda x: extract_names(x))

# ── statistics ────────────────────────────────────────────────────────────────
total_movies  = len(df)
avg_rating    = df['vote_average'].mean()
avg_budget    = df['budget_clean'].mean()
avg_revenue   = df['revenue_clean'].mean()
avg_runtime   = df['runtime'].mean()
top_rated     = df[df['vote_count'] >= 100].nlargest(5, 'vote_average')[['title','vote_average','vote_count']]
top_revenue   = df.nlargest(5, 'revenue_clean')[['title','revenue_clean']]
top_budget    = df.nlargest(5, 'budget_clean')[['title','budget_clean']]

# genres frequency
from collections import Counter
all_genres = [g for sub in df['genres_list'] for g in sub]
genre_counts = pd.Series(Counter(all_genres)).sort_values(ascending=False)

# languages
lang_counts = df['original_language'].value_counts().head(10)

# yearly counts
yearly = df.groupby('release_year').size().reset_index(name='count')
yearly = yearly[(yearly['release_year'] >= 1990) & (yearly['release_year'] <= 2017)]

# avg rating per genre
genre_rating = {}
for _, row in df.iterrows():
    for g in row['genres_list']:
        genre_rating.setdefault(g, []).append(row['vote_average'])
genre_avg_rating = pd.Series({k: sum(v)/len(v) for k,v in genre_rating.items()}).sort_values(ascending=False)

# directors
def get_director(crew_val):
    for item in safe_parse(crew_val):
        if item.get('job') == 'Director':
            return item.get('name')
    return None

df['director'] = df['crew'].apply(get_director)
top_directors = df['director'].value_counts().head(10)

# top actors
all_actors = []
for val in df['cast']:
    all_actors.extend(extract_names(val, key='name', n=3))
top_actors = pd.Series(Counter(all_actors)).sort_values(ascending=False).head(10)

# budget vs revenue correlation
budget_rev = df[['budget_clean','revenue_clean','vote_average']].dropna()

# vote distribution
vote_bins = pd.cut(df['vote_average'], bins=[0,2,4,5,6,7,8,10],
                   labels=['0-2','2-4','4-5','5-6','6-7','7-8','8-10'])
vote_dist = vote_bins.value_counts().sort_index()

# ── CHARTS ───────────────────────────────────────────────────────────────────
charts = {}

# 1. Genre popularity
fig, ax = plt.subplots(figsize=(10,5))
genre_counts.head(15).plot(kind='bar', ax=ax, color='steelblue', edgecolor='white')
ax.set_title('Top 15 Genres by Number of Movies', fontsize=14, fontweight='bold')
ax.set_xlabel('Genre'); ax.set_ylabel('Number of Movies')
ax.tick_params(axis='x', rotation=35)
fig.tight_layout()
charts['genre_popularity'] = fig_to_b64(fig)

# 2. Movies per year
fig, ax = plt.subplots(figsize=(11,4))
ax.fill_between(yearly['release_year'], yearly['count'], alpha=0.4, color='royalblue')
ax.plot(yearly['release_year'], yearly['count'], color='royalblue', linewidth=2)
ax.set_title('Movies Released Per Year (1990–2017)', fontsize=14, fontweight='bold')
ax.set_xlabel('Year'); ax.set_ylabel('Count')
fig.tight_layout()
charts['movies_per_year'] = fig_to_b64(fig)

# 3. Rating distribution
fig, ax = plt.subplots(figsize=(9,4))
vote_dist.plot(kind='bar', ax=ax, color='mediumseagreen', edgecolor='white')
ax.set_title('Vote Average Distribution', fontsize=14, fontweight='bold')
ax.set_xlabel('Rating Band'); ax.set_ylabel('Number of Movies')
ax.tick_params(axis='x', rotation=0)
fig.tight_layout()
charts['rating_dist'] = fig_to_b64(fig)

# 4. Average rating per genre
fig, ax = plt.subplots(figsize=(10,5))
genre_avg_rating.head(15).plot(kind='barh', ax=ax, color='darkorange', edgecolor='white')
ax.set_title('Average Rating by Genre (Top 15)', fontsize=14, fontweight='bold')
ax.set_xlabel('Avg Rating'); ax.set_ylabel('Genre')
ax.invert_yaxis()
fig.tight_layout()
charts['genre_avg_rating'] = fig_to_b64(fig)

# 5. Top directors by movie count
fig, ax = plt.subplots(figsize=(9,5))
top_directors.plot(kind='barh', ax=ax, color='slateblue', edgecolor='white')
ax.set_title('Top 10 Most Prolific Directors', fontsize=14, fontweight='bold')
ax.set_xlabel('Number of Movies'); ax.set_ylabel('Director')
ax.invert_yaxis()
fig.tight_layout()
charts['top_directors'] = fig_to_b64(fig)

# 6. Top actors
fig, ax = plt.subplots(figsize=(9,5))
top_actors.plot(kind='barh', ax=ax, color='tomato', edgecolor='white')
ax.set_title('Top 10 Most Appeared Actors (lead/top-3 roles)', fontsize=14, fontweight='bold')
ax.set_xlabel('Number of Movies'); ax.set_ylabel('Actor')
ax.invert_yaxis()
fig.tight_layout()
charts['top_actors'] = fig_to_b64(fig)

# 7. Budget vs Revenue scatter
fig, ax = plt.subplots(figsize=(8,6))
sc = ax.scatter(budget_rev['budget_clean']/1e6, budget_rev['revenue_clean']/1e6,
                alpha=0.35, c=budget_rev['vote_average'], cmap='YlOrRd', s=18)
plt.colorbar(sc, ax=ax, label='Vote Average')
ax.set_title('Budget vs Revenue (USD millions)', fontsize=14, fontweight='bold')
ax.set_xlabel('Budget ($M)'); ax.set_ylabel('Revenue ($M)')
fig.tight_layout()
charts['budget_vs_revenue'] = fig_to_b64(fig)

# 8. Language distribution
fig, ax = plt.subplots(figsize=(8,4))
lang_counts.plot(kind='bar', ax=ax, color='cadetblue', edgecolor='white')
ax.set_title('Top 10 Original Languages', fontsize=14, fontweight='bold')
ax.set_xlabel('Language Code'); ax.set_ylabel('Number of Movies')
ax.tick_params(axis='x', rotation=0)
fig.tight_layout()
charts['language_dist'] = fig_to_b64(fig)

# 9. Runtime distribution
fig, ax = plt.subplots(figsize=(9,4))
df['runtime'].dropna().plot(kind='hist', bins=40, ax=ax, color='mediumpurple',
                             edgecolor='white', density=True)
ax.set_title('Movie Runtime Distribution (minutes)', fontsize=14, fontweight='bold')
ax.set_xlabel('Runtime (min)'); ax.set_ylabel('Density')
fig.tight_layout()
charts['runtime_dist'] = fig_to_b64(fig)

# 10. Top 10 by revenue
fig, ax = plt.subplots(figsize=(10,5))
rev_data = df.nlargest(10,'revenue_clean')[['title','revenue_clean']].sort_values('revenue_clean')
ax.barh(rev_data['title'], rev_data['revenue_clean']/1e9, color='goldenrod', edgecolor='white')
ax.set_title('Top 10 Highest Grossing Movies', fontsize=14, fontweight='bold')
ax.set_xlabel('Revenue (USD Billion)'); ax.set_ylabel('')
fig.tight_layout()
charts['top_revenue_chart'] = fig_to_b64(fig)

# ── save result ───────────────────────────────────────────────────────────────
result = {
    'stats': {
        'total_movies': int(total_movies),
        'avg_rating': round(float(avg_rating), 2),
        'avg_budget_m': round(float(avg_budget)/1e6, 1) if pd.notna(avg_budget) else 'N/A',
        'avg_revenue_m': round(float(avg_revenue)/1e6, 1) if pd.notna(avg_revenue) else 'N/A',
        'avg_runtime': round(float(avg_runtime), 1) if pd.notna(avg_runtime) else 'N/A',
        'unique_genres': int(len(genre_counts)),
        'unique_languages': int(df['original_language'].nunique()),
        'unique_directors': int(df['director'].nunique()),
    },
    'top_rated': top_rated.to_dict(orient='records'),
    'top_revenue': top_revenue.to_dict(orient='records'),
    'genre_counts': genre_counts.head(15).to_dict(),
    'charts': charts
}

with open('analysis_result.json', 'w') as f:
    json.dump(result, f)

print('DONE')
print(json.dumps(result['stats'], indent=2))
