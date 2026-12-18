import json

with open('distribution_charts.json') as f:
    charts = json.load(f)

col_order = ['budget', 'revenue', 'runtime', 'popularity', 'vote_average', 'vote_count']
col_titles = {
    'budget':       'Budget',
    'revenue':      'Revenue',
    'runtime':      'Runtime',
    'popularity':   'Popularity',
    'vote_average': 'Vote Average',
    'vote_count':   'Vote Count',
}

def skew_badge(label, color):
    bg_map = {
        '#dc2626': '#fee2e2',
        '#d97706': '#fef3c7',
        '#7c3aed': '#ede9fe',
        '#2563eb': '#dbeafe',
        '#16a34a': '#d1fae5',
    }
    bg = bg_map.get(color, '#f3f4f6')
    return f'<span class="dist-skew-badge" style="background:{bg};color:{color};">{label}</span>'

def stat_mini(label, value):
    return f'<div class="dist-stat"><div class="dist-stat-val">{value}</div><div class="dist-stat-lbl">{label}</div></div>'

def outlier_badge(n, side):
    if n == 0:
        return f'<span class="out-badge out-none">0 {side}</span>'
    elif n < 20:
        return f'<span class="out-badge out-few">{n} {side}</span>'
    else:
        return f'<span class="out-badge out-many">{n} {side}</span>'

def fmt_val(val, prefix, unit, divisor):
    if divisor == 1_000_000:
        return f'{prefix}{val:.1f} M'
    else:
        return f'{prefix}{val:.2f}{" "+unit if unit else ""}'

cards = ''
for col in col_order:
    s   = charts[col + '_stats']
    b64 = charts[col]
    pfx = s['prefix']
    unt = s['unit'].strip()
    div = s['divisor']
    title = col_titles[col]

    mean_fmt   = fmt_val(s['mean'],   pfx, unt, div)
    median_fmt = fmt_val(s['median'], pfx, unt, div)
    std_fmt    = fmt_val(s['std'],    pfx, unt, div)
    q1_fmt     = fmt_val(s['q1'],     pfx, unt, div)
    q3_fmt     = fmt_val(s['q3'],     pfx, unt, div)

    cards += f'''
<div class="dist-card">
  <div class="dist-card-header">
    <div class="dist-card-title">{title}</div>
    <div class="dist-card-meta">
      {skew_badge(s["skew_label"], s["skew_color"])}
      <span class="dist-n-badge">n = {s["n"]:,}</span>
    </div>
  </div>

  <img src="data:image/png;base64,{b64}" alt="{title} distribution" class="dist-chart-img"/>

  <div class="dist-stats-row">
    {stat_mini("Mean",   mean_fmt)}
    {stat_mini("Median", median_fmt)}
    {stat_mini("Std Dev",std_fmt)}
    {stat_mini("Q1",     q1_fmt)}
    {stat_mini("Q3",     q3_fmt)}
    {stat_mini("Skewness", str(s["skew"]))}
    {stat_mini("Kurtosis", str(s["kurt"]))}
  </div>

  <div class="dist-outlier-row">
    <span style="font-size:0.8rem;color:#6b7280;font-weight:600;">Outliers (IQR ×1.5):</span>
    {outlier_badge(s["out_low"],  "low")}
    {outlier_badge(s["out_high"], "high")}
  </div>

  <div class="dist-note">{s["note"]}</div>
</div>
'''

section = f'''
  <!-- ══ DATA DISTRIBUTION SECTION ════════════════════════════════════════ -->
  <div class="section-title" id="data-distribution">📊 Data Distribution</div>

  <div class="dist-intro-box">
    <p>Each numerical column is examined using a <strong>histogram + KDE overlay</strong> (top panel)
    and a <strong>box plot</strong> (bottom panel) to reveal the shape, spread, and outlier profile of
    every variable. The <span style="color:#dc2626;font-weight:600;">red dashed line</span> marks the
    <strong>mean</strong> and the <span style="color:#16a34a;font-weight:600;">green dotted line</span>
    marks the <strong>median</strong>. A large gap between mean and median signals heavy skew.
    Box-plot whiskers extend to 1.5× IQR; dots beyond are outliers.</p>
  </div>

  <div class="dist-legend-row">
    <span class="dist-legend-chip" style="background:#fee2e2;color:#dc2626;">Strongly Right-Skewed</span>
    <span class="dist-legend-chip" style="background:#fef3c7;color:#d97706;">Mildly Right-Skewed</span>
    <span class="dist-legend-chip" style="background:#d1fae5;color:#16a34a;">Approximately Normal</span>
    <span class="dist-legend-chip" style="background:#dbeafe;color:#2563eb;">Mildly Left-Skewed</span>
    <span class="dist-legend-chip" style="background:#ede9fe;color:#7c3aed;">Strongly Left-Skewed</span>
  </div>

  <div class="dist-grid">
    {cards}
  </div>
  <!-- ══ END DISTRIBUTION ══════════════════════════════════════════════════ -->
'''

with open('distribution_section.html', 'w', encoding='utf-8') as f:
    f.write(section)

print('distribution_section.html written — length:', len(section))
