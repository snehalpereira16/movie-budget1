import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
from scipy import stats as sc
import base64, io, json, warnings
warnings.filterwarnings('ignore')

sns.set_theme(style='whitegrid')
plt.rcParams.update({'figure.dpi': 130, 'font.family': 'DejaVu Sans',
                     'axes.spines.top': False, 'axes.spines.right': False})

ACCENT = '#3b82d4'
BOX_COLOR = '#6d28d9'

# ── load & clean ──────────────────────────────────────────────────────────────
movies  = pd.read_csv('tmdb_5000_movies.csv')
credits = pd.read_csv('tmdb_5000_credits.csv')
df = movies.merge(credits, left_on='id', right_on='movie_id', how='left')
df = df.drop(columns=['movie_id','title_y']).rename(columns={'title_x':'title'})
df['budget']  = df['budget'].replace(0, np.nan)
df['revenue'] = df['revenue'].replace(0, np.nan)
df['runtime'] = df['runtime'].replace(0, np.nan)
df.loc[df['vote_count'] == 0, 'vote_average'] = np.nan

# ── helpers ───────────────────────────────────────────────────────────────────
def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    b64 = base64.b64encode(buf.read()).decode()
    plt.close(fig)
    return b64

def skew_label(skew):
    if   skew >  2:   return 'Strongly Right-Skewed', '#dc2626'
    elif skew >  0.5: return 'Mildly Right-Skewed',   '#d97706'
    elif skew < -2:   return 'Strongly Left-Skewed',  '#7c3aed'
    elif skew < -0.5: return 'Mildly Left-Skewed',    '#2563eb'
    else:             return 'Approximately Normal',  '#16a34a'

def dist_type_note(col, skew, kurt):
    notes = {
        'budget':       'Most films have modest budgets. A few blockbusters push the tail far right, creating a classic log-normal-like distribution.',
        'revenue':      'Revenue is even more right-skewed than budget — a handful of mega-hits earn disproportionately huge grosses.',
        'runtime':      'Most movies cluster around 90–120 min. Very short films and epics (>200 min) are rare outliers on both ends.',
        'popularity':   'Nearly all movies score low popularity; a tiny handful of viral hits produce an extreme right tail.',
        'vote_average': 'Ratings are roughly bell-shaped, centered near 6.2. Slight left skew — very low ratings are uncommon.',
        'vote_count':   'Highly right-skewed — most movies receive few votes while blockbusters accumulate tens of thousands.',
    }
    return notes.get(col, '')

# ── column metadata ───────────────────────────────────────────────────────────
col_config = {
    'budget':       ('Budget (USD)',        '$',   1_000_000, 'M',  30),
    'revenue':      ('Revenue (USD)',       '$',   1_000_000, 'M',  35),
    'runtime':      ('Runtime (minutes)',   '',    1,         'min',30),
    'popularity':   ('Popularity Score',    '',    1,         '',   40),
    'vote_average': ('Vote Average',        '',    1,         '/10',30),
    'vote_count':   ('Vote Count',          '',    1,         '',   35),
}

charts = {}

for col, (label, prefix, divisor, unit, bins) in col_config.items():
    series = df[col].dropna() / divisor
    n       = len(series)
    mean    = series.mean()
    median  = series.median()
    std     = series.std()
    skew_v  = series.skew()
    kurt_v  = series.kurtosis()
    q1, q3  = series.quantile(.25), series.quantile(.75)
    iqr     = q3 - q1
    out_hi  = int((series > q3 + 1.5*iqr).sum())
    out_lo  = int((series < q1 - 1.5*iqr).sum())
    slabel, scolor = skew_label(skew_v)

    # ── combined figure: histogram (top) + boxplot (bottom) ──────────────────
    fig = plt.figure(figsize=(9, 6))
    gs  = fig.add_gridspec(2, 1, height_ratios=[3.5, 1], hspace=0.08)
    ax_hist = fig.add_subplot(gs[0])
    ax_box  = fig.add_subplot(gs[1], sharex=ax_hist)

    # histogram with KDE overlay
    sns.histplot(series, bins=bins, ax=ax_hist, color=ACCENT, alpha=0.72,
                 edgecolor='white', linewidth=0.4, stat='count')
    ax2 = ax_hist.twinx()
    sns.kdeplot(series, ax=ax2, color='#1d4ed8', linewidth=2.2, fill=False)
    ax2.set_ylabel('Density', fontsize=9, color='#1d4ed8')
    ax2.tick_params(axis='y', labelcolor='#1d4ed8', labelsize=8)
    ax2.set_ylim(bottom=0)
    ax2.spines['top'].set_visible(False)

    # mean & median lines
    ax_hist.axvline(mean,   color='#dc2626', linewidth=1.8, linestyle='--', label=f'Mean: {prefix}{mean:.1f}{unit}')
    ax_hist.axvline(median, color='#16a34a', linewidth=1.8, linestyle=':',  label=f'Median: {prefix}{median:.1f}{unit}')
    ax_hist.legend(fontsize=8.5, framealpha=0.85)
    ax_hist.set_ylabel('Count', fontsize=10)
    ax_hist.set_title(f'{label} — Distribution', fontsize=13, fontweight='bold', pad=10)
    ax_hist.tick_params(axis='x', labelbottom=False)
    ax_hist.set_xlabel('')

    # boxplot
    ax_box.boxplot(series.dropna(), vert=False, patch_artist=True, widths=0.55,
                   boxprops=dict(facecolor='#ede9fe', color=BOX_COLOR, linewidth=1.5),
                   medianprops=dict(color='#16a34a', linewidth=2.2),
                   whiskerprops=dict(color=BOX_COLOR, linewidth=1.4),
                   capprops=dict(color=BOX_COLOR, linewidth=1.6),
                   flierprops=dict(marker='o', markerfacecolor='#f87171',
                                   markersize=3.5, alpha=0.5, markeredgecolor='none'))
    ax_box.set_yticks([])
    ax_box.set_xlabel(f'{label}  ({unit.strip() or "value"})', fontsize=10)
    ax_box.tick_params(axis='x', labelsize=8.5)

    fig.tight_layout()
    charts[col] = fig_to_b64(fig)

    # store stats too
    charts[col + '_stats'] = {
        'n': n, 'mean': round(float(mean),2), 'median': round(float(median),2),
        'std': round(float(std),2), 'skew': round(float(skew_v),3),
        'kurt': round(float(kurt_v),3), 'q1': round(float(q1),2),
        'q3': round(float(q3),2), 'iqr': round(float(iqr),2),
        'out_low': out_lo, 'out_high': out_hi,
        'skew_label': slabel, 'skew_color': scolor,
        'note': dist_type_note(col, skew_v, kurt_v),
        'unit': unit, 'prefix': prefix, 'divisor': divisor,
    }

with open('distribution_charts.json', 'w') as f:
    json.dump(charts, f)

print('All charts saved.')
for col in col_config:
    s = charts[col+'_stats']
    print(f"  {col}: skew={s['skew']}  label={s['skew_label']}")
