with open('distribution_section.html', 'r', encoding='utf-8') as f:
    dist_html = f.read()

with open('tmdb_analysis_report.html', 'r', encoding='utf-8') as f:
    report = f.read()

# 1. New CSS
new_css = '''
  /* ── Data Distribution section ───────────────────────────────────────── */
  .dist-intro-box { background:#fff; border:1px solid #e5e7eb; border-radius:10px; padding:18px 22px; margin-bottom:18px; line-height:1.75; box-shadow:0 1px 4px rgba(0,0,0,.06); }
  .dist-legend-row { display:flex; flex-wrap:wrap; gap:8px; margin-bottom:22px; align-items:center; }
  .dist-legend-chip { font-size:0.78rem; font-weight:700; padding:3px 11px; border-radius:20px; }
  .dist-grid { display:grid; grid-template-columns: repeat(auto-fit, minmax(480px, 1fr)); gap:24px; }
  .dist-card { background:#fff; border:1px solid #e5e7eb; border-radius:12px; padding:20px 20px 16px; box-shadow:0 1px 5px rgba(0,0,0,.07); display:flex; flex-direction:column; gap:12px; }
  .dist-card-header { display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px; }
  .dist-card-title  { font-size:1.05rem; font-weight:800; color:#1a237e; }
  .dist-card-meta   { display:flex; align-items:center; gap:8px; flex-wrap:wrap; }
  .dist-skew-badge  { font-size:0.74rem; font-weight:700; padding:3px 10px; border-radius:20px; white-space:nowrap; }
  .dist-n-badge     { font-size:0.74rem; font-weight:600; padding:3px 10px; border-radius:20px; background:#f3f4f6; color:#374151; white-space:nowrap; }
  .dist-chart-img   { width:100%; height:auto; border-radius:8px; border:1px solid #f1f5f9; }
  .dist-stats-row   { display:flex; flex-wrap:wrap; gap:0; border:1px solid #e5e7eb; border-radius:8px; overflow:hidden; }
  .dist-stat        { flex:1; min-width:70px; padding:8px 10px; text-align:center; border-right:1px solid #e5e7eb; background:#f9fafb; }
  .dist-stat:last-child { border-right:none; }
  .dist-stat-val    { font-size:0.88rem; font-weight:800; color:#1a237e; white-space:nowrap; }
  .dist-stat-lbl    { font-size:0.72rem; color:#9ca3af; text-transform:uppercase; letter-spacing:0.3px; margin-top:2px; }
  .dist-outlier-row { display:flex; align-items:center; gap:8px; flex-wrap:wrap; }
  .out-badge  { font-size:0.76rem; font-weight:700; padding:2px 10px; border-radius:20px; }
  .out-none   { background:#f0fdf4; color:#15803d; }
  .out-few    { background:#fef9c3; color:#a16207; }
  .out-many   { background:#fee2e2; color:#b91c1c; }
  .dist-note  { font-size:0.85rem; color:#4b5563; line-height:1.65; padding:10px 12px; background:#f8fafc; border-left:3px solid #3b82d4; border-radius:0 6px 6px 0; }
  @media (max-width:700px) { .dist-grid { grid-template-columns:1fr; } }
'''

report = report.replace('</style>', new_css + '</style>', 1)

# 2. Insert distribution section right before Key Statistics
marker = '  <div class="section-title">📊 Key Statistics at a Glance</div>'
report = report.replace(marker, dist_html + '\n\n' + marker, 1)

with open('tmdb_analysis_report.html', 'w', encoding='utf-8') as f:
    f.write(report)

print('Done. File size:', len(report), 'chars')
