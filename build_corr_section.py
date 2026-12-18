import json

with open('correlation_charts.json') as f:
    data = json.load(f)

pair_stats = data['pair_stats']
all_pairs  = data['all_pairs']
charts     = data

def fig_img(key, alt=''):
    return f'<img src="data:image/png;base64,{charts[key]}" alt="{alt}" class="corr-img"/>'

def r_color(r):
    a = abs(r)
    if   a >= 0.7: col = ('#16a34a','#d1fae5') if r > 0 else ('#b91c1c','#fee2e2')
    elif a >= 0.4: col = ('#0369a1','#dbeafe') if r > 0 else ('#7c3aed','#ede9fe')
    elif a >= 0.1: col = ('#374151','#f3f4f6')
    else:          col = ('#9ca3af','#f9fafb')
    return col

def r_badge(r):
    color, bg = r_color(r)
    return f'<span class="corr-r-badge" style="color:{color};background:{bg};">{r:+.3f}</span>'

def strength_badge(s, d):
    cfg = {
        ('Strong',     'Positive'): ('#16a34a','#d1fae5'),
        ('Strong',     'Negative'): ('#b91c1c','#fee2e2'),
        ('Moderate',   'Positive'): ('#0369a1','#dbeafe'),
        ('Moderate',   'Negative'): ('#7c3aed','#ede9fe'),
        ('Weak',       'Positive'): ('#374151','#f1f5f9'),
        ('Weak',       'Negative'): ('#374151','#f1f5f9'),
        ('Negligible', 'Positive'): ('#9ca3af','#f9fafb'),
        ('Negligible', 'Negative'): ('#9ca3af','#f9fafb'),
    }
    color, bg = cfg.get((s, d), ('#6b7280','#f3f4f6'))
    return f'<span class="corr-str-badge" style="color:{color};background:{bg};">{s} {d}</span>'

def p_badge(p):
    if   p < 0.001: return '<span class="p-sig p-high">p &lt; 0.001 ✓</span>'
    elif p < 0.05:  return '<span class="p-sig p-mid">p &lt; 0.05 ✓</span>'
    else:           return '<span class="p-sig p-no">p ≥ 0.05 ✗</span>'

# ── All-pairs table ───────────────────────────────────────────────────────────
pair_rows = ''
for i, p in enumerate(sorted(all_pairs, key=lambda x: -abs(x['pearson']))):
    cls = 'corr-row-alt' if i % 2 else ''
    pair_rows += f'''<tr class="{cls}">
  <td><strong>{p["col_a"]}</strong></td>
  <td><strong>{p["col_b"]}</strong></td>
  <td>{r_badge(p["pearson"])}</td>
  <td>{r_badge(p["spearman"])}</td>
  <td>{strength_badge(p["strength"], p["direction"])}</td>
  <td>{p_badge(p["p"])}</td>
  <td style="color:#6b7280;font-size:0.82rem;">{p["n"]:,}</td>
</tr>\n'''

# ── Key scatter pair cards ────────────────────────────────────────────────────
scatter_interpretations = {
    'budget × revenue':       'Higher budgets are strongly associated with higher revenues (r = 0.71). But variance is wide — big budgets do not guarantee success.',
    'budget × vote_average':  'Almost no linear relationship (r ≈ 0.00). Money does not buy critical acclaim; audience ratings are independent of spend.',
    'revenue × vote_count':   'Strong positive link (r = 0.76). Popular films attract both viewers and voters — box-office success drives TMDB engagement.',
    'popularity × vote_count':'The strongest relationship in the dataset (ρ = 0.96 Spearman). TMDB popularity is essentially driven by how many people voted.',
    'runtime × vote_average': 'Weak positive relationship (r = 0.36). Slightly longer films tend to rate higher — possibly because they tackle more complex stories.',
    'budget × popularity':    'Moderate positive link (r = 0.46). High-budget marketing pushes awareness, but many low-budget films still achieve high popularity.',
}

scatter_cards = ''
for ps in pair_stats:
    pair_key = ps['pair'].replace(' × ', ' × ')
    interp = scatter_interpretations.get(ps['pair'], '')
    p_txt = '< 0.001' if ps['p'] < 0.001 else f'= {ps["p"]:.3f}'
    color, bg = r_color(ps['r'])
    scatter_cards += f'''
<div class="corr-scatter-card">
  <div class="corr-scatter-header">
    <div class="corr-scatter-title">{ps["title"]}</div>
    <div class="corr-scatter-badges">
      <span class="corr-r-badge" style="color:{color};background:{bg};">r = {ps["r"]:+.3f}</span>
      <span class="corr-r-badge" style="color:#0369a1;background:#dbeafe;">R² = {ps["r2"]:.3f}</span>
      <span class="p-sig {'p-high' if ps["p"] < 0.001 else 'p-mid'}">p {p_txt}</span>
      <span class="corr-n">n = {ps["n"]:,}</span>
    </div>
  </div>
  {fig_img(ps["key"], ps["title"])}
  <div class="corr-interp">{interp}</div>
</div>
'''

section = f'''
  <!-- ══ CORRELATION SECTION ══════════════════════════════════════════════ -->
  <div class="section-title" id="data-correlation">🔗 Data Correlation</div>

  <div class="corr-intro-box">
    <p>Correlation measures how strongly two variables move together.
    <strong>Pearson r</strong> captures linear relationships; <strong>Spearman ρ</strong> captures
    monotonic (rank-based) relationships and is more robust to outliers and skewed data.
    Both range from <strong>−1</strong> (perfect negative) to <strong>+1</strong> (perfect positive).
    Statistical significance (p-value) tells us whether the correlation is unlikely to be random chance.</p>
    <div class="corr-strength-legend">
      <span class="corr-str-badge" style="color:#16a34a;background:#d1fae5;">Strong Positive  |r| ≥ 0.7</span>
      <span class="corr-str-badge" style="color:#0369a1;background:#dbeafe;">Moderate Positive  |r| ≥ 0.4</span>
      <span class="corr-str-badge" style="color:#374151;background:#f1f5f9;">Weak  |r| ≥ 0.1</span>
      <span class="corr-str-badge" style="color:#9ca3af;background:#f9fafb;">Negligible  |r| &lt; 0.1</span>
      <span class="corr-str-badge" style="color:#b91c1c;background:#fee2e2;">Strong Negative  r ≤ −0.7</span>
    </div>
  </div>

  <!-- Heatmaps -->
  <div class="corr-heatmap-row">
    <div class="corr-heatmap-card">
      <div class="corr-hm-title">Pearson Correlation Matrix <span class="corr-hm-sub">(linear)</span></div>
      {fig_img('pearson_heatmap', 'Pearson heatmap')}
      <div class="corr-hm-note">Measures linear co-movement. Good for normally distributed variables.</div>
    </div>
    <div class="corr-heatmap-card">
      <div class="corr-hm-title">Spearman Correlation Matrix <span class="corr-hm-sub">(rank)</span></div>
      {fig_img('spearman_heatmap', 'Spearman heatmap')}
      <div class="corr-hm-note">Rank-based — robust to outliers &amp; skew. Preferred for this dataset.</div>
    </div>
  </div>

  <!-- Scatter matrix -->
  <div class="corr-pairplot-wrap">
    <div class="corr-hm-title" style="padding:16px 20px 0;">Scatter Matrix — All Variable Pairs</div>
    <div class="corr-hm-note" style="padding:4px 20px 10px;">Diagonal shows KDE of each variable. Off-diagonal shows scatter between every pair.</div>
    {fig_img('pairplot', 'Scatter matrix')}
  </div>

  <!-- Summary stats table -->
  <div class="corr-section-sub">📋 All Pair Correlations — Ranked by |r|</div>
  <div class="corr-table-wrap">
    <table class="corr-table">
      <thead>
        <tr>
          <th>Column A</th><th>Column B</th>
          <th>Pearson r</th><th>Spearman ρ</th>
          <th>Relationship</th><th>Significance</th><th>n</th>
        </tr>
      </thead>
      <tbody>{pair_rows}</tbody>
    </table>
  </div>

  <!-- Key scatter plots with regression lines -->
  <div class="corr-section-sub">🔍 Key Pair Deep-Dives (with Regression Lines)</div>
  <div class="corr-scatter-grid">
    {scatter_cards}
  </div>
  <!-- ══ END CORRELATION ═══════════════════════════════════════════════════ -->
'''

with open('correlation_section.html', 'w', encoding='utf-8') as f:
    f.write(section)

print('correlation_section.html written — length:', len(section))
