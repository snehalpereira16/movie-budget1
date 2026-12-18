import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from scipy import stats as sc
import base64, io, json, warnings
warnings.filterwarnings('ignore')

sns.set_theme(style='whitegrid')
plt.rcParams.update({'figure.dpi': 130, 'font.family': 'DejaVu Sans',
                     'axes.spines.top': False, 'axes.spines.right': False})

# ── load & clean ──────────────────────────────────────────────────────────────
movies  = pd.read_csv('tmdb_5000_movies.csv')
credits = pd.read_csv('tmdb_5000_credits.csv')
df = movies.merge(credits, left_on='id', right_on='movie_id', how='left')
df = df.drop(columns=['movie_id','title_y']).rename(columns={'title_x':'title'})
df['budget']  = df['budget'].replace(0, np.nan)
df['revenue'] = df['revenue'].replace(0, np.nan)
df['runtime'] = df['runtime'].replace(0, np.nan)
df.loc[df['vote_count'] == 0, 'vote_average'] = np.nan

NUM_COLS = ['budget', 'revenue', 'runtime', 'popularity', 'vote_average', 'vote_count']
LABELS   = ['Budget', 'Revenue', 'Runtime', 'Popularity', 'Vote Avg', 'Vote Count']

corr_df = df[NUM_COLS].copy()
corr_df.columns = LABELS

def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    b64 = base64.b64encode(buf.read()).decode()
    plt.close(fig)
    return b64

charts = {}
pair_stats = []   # for the table

# ─────────────────────────────────────────────────────────────────────────────
# 1. Pearson & Spearman correlation matrices
# ─────────────────────────────────────────────────────────────────────────────
pearson  = corr_df.corr(method='pearson')
spearman = corr_df.corr(method='spearman')

# ── heatmap: Pearson ──────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 6.5))
mask = np.triu(np.ones_like(pearson, dtype=bool))
cmap = sns.diverging_palette(220, 20, as_cmap=True)
sns.heatmap(pearson, mask=mask, cmap=cmap, vmin=-1, vmax=1,
            annot=True, fmt='.2f', linewidths=0.6, linecolor='#e5e7eb',
            annot_kws={'size': 11, 'weight': 'bold'},
            square=True, ax=ax, cbar_kws={'shrink': 0.75})
ax.set_title('Pearson Correlation Matrix (linear)', fontsize=13, fontweight='bold', pad=12)
ax.tick_params(axis='x', rotation=30, labelsize=10)
ax.tick_params(axis='y', rotation=0,  labelsize=10)
fig.tight_layout()
charts['pearson_heatmap'] = fig_to_b64(fig)

# ── heatmap: Spearman ─────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 6.5))
sns.heatmap(spearman, mask=mask, cmap=cmap, vmin=-1, vmax=1,
            annot=True, fmt='.2f', linewidths=0.6, linecolor='#e5e7eb',
            annot_kws={'size': 11, 'weight': 'bold'},
            square=True, ax=ax, cbar_kws={'shrink': 0.75})
ax.set_title('Spearman Correlation Matrix (rank)', fontsize=13, fontweight='bold', pad=12)
ax.tick_params(axis='x', rotation=30, labelsize=10)
ax.tick_params(axis='y', rotation=0,  labelsize=10)
fig.tight_layout()
charts['spearman_heatmap'] = fig_to_b64(fig)

# ─────────────────────────────────────────────────────────────────────────────
# 2. Pairplot (scatter matrix)
# ─────────────────────────────────────────────────────────────────────────────
pp = sns.pairplot(corr_df.dropna(), kind='scatter', diag_kind='kde',
                  plot_kws=dict(alpha=0.25, s=10, color='#3b82d4', edgecolors='none'),
                  diag_kws=dict(color='#3b82d4', fill=True, alpha=0.5))
pp.figure.suptitle('Scatter Matrix — All Numerical Pairs', fontsize=13,
                   fontweight='bold', y=1.01)
pp.figure.set_size_inches(11, 9)
charts['pairplot'] = fig_to_b64(pp.figure)

# ─────────────────────────────────────────────────────────────────────────────
# 3. Key scatter pairs with regression lines
# ─────────────────────────────────────────────────────────────────────────────
key_pairs = [
    ('budget',  'revenue',      'Budget vs Revenue',      'Budget ($M)',    'Revenue ($M)',    1e6, 1e6),
    ('budget',  'vote_average', 'Budget vs Vote Average', 'Budget ($M)',    'Rating (/10)',    1e6, 1  ),
    ('revenue', 'vote_count',   'Revenue vs Vote Count',  'Revenue ($M)',   'Vote Count',      1e6, 1  ),
    ('popularity','vote_count', 'Popularity vs Vote Count','Popularity',    'Vote Count',      1,   1  ),
    ('runtime', 'vote_average', 'Runtime vs Vote Average','Runtime (min)',  'Rating (/10)',    1,   1  ),
    ('budget',  'popularity',   'Budget vs Popularity',   'Budget ($M)',    'Popularity',      1e6, 1  ),
]

for col_x, col_y, title, xlabel, ylabel, div_x, div_y in key_pairs:
    sub = df[[col_x, col_y]].dropna()
    x = sub[col_x] / div_x
    y = sub[col_y] / div_y

    slope, intercept, r, p, se = sc.linregress(x, y)
    r2 = r**2

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(x, y, alpha=0.25, s=12, color='#3b82d4', edgecolors='none')
    # regression line
    xline = np.linspace(x.min(), x.max(), 300)
    ax.plot(xline, slope * xline + intercept, color='#dc2626', linewidth=2,
            label=f'r = {r:.3f}  |  R² = {r2:.3f}  |  p {"< 0.001" if p < 0.001 else f"= {p:.3f}"}')
    ax.set_title(title, fontsize=13, fontweight='bold')
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.legend(fontsize=9, framealpha=0.85)
    fig.tight_layout()
    key = f'scatter_{col_x}_{col_y}'
    charts[key] = fig_to_b64(fig)

    pair_stats.append({
        'pair': f'{col_x} × {col_y}',
        'title': title,
        'r':  round(float(r),  3),
        'r2': round(float(r2), 3),
        'p':  float(p),
        'n':  len(sub),
        'key': key,
    })

# ─────────────────────────────────────────────────────────────────────────────
# 4. Full Pearson table (all pairs)
# ─────────────────────────────────────────────────────────────────────────────
all_pairs = []
cols = NUM_COLS
for i in range(len(cols)):
    for j in range(i+1, len(cols)):
        sub = df[[cols[i], cols[j]]].dropna()
        if len(sub) < 10:
            continue
        r, p = sc.pearsonr(sub[cols[i]], sub[cols[j]])
        rho, _ = sc.spearmanr(sub[cols[i]], sub[cols[j]])
        def strength(r):
            a = abs(r)
            if a >= 0.7: return 'Strong'
            elif a >= 0.4: return 'Moderate'
            elif a >= 0.1: return 'Weak'
            else: return 'Negligible'
        def direction(r):
            return 'Positive' if r >= 0 else 'Negative'
        all_pairs.append({
            'col_a': LABELS[i], 'col_b': LABELS[j],
            'pearson': round(float(r), 3),
            'spearman': round(float(rho), 3),
            'p': float(p),
            'n': len(sub),
            'strength': strength(r),
            'direction': direction(r),
        })

charts['pair_stats']  = pair_stats
charts['all_pairs']   = all_pairs
charts['pearson_mat'] = pearson.round(3).to_dict()
charts['spearman_mat']= spearman.round(3).to_dict()

with open('correlation_charts.json', 'w') as f:
    json.dump(charts, f)

print('Done.')
for p in all_pairs:
    print(f"  {p['col_a']:12s} × {p['col_b']:12s}  r={p['pearson']:6.3f}  rho={p['spearman']:6.3f}  {p['strength']} {p['direction']}")
