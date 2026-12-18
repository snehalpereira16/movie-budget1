with open('correlation_section.html', 'r', encoding='utf-8') as f:
    corr_html = f.read()

with open('tmdb_analysis_report.html', 'r', encoding='utf-8') as f:
    report = f.read()

new_css = '''
  /* ── Correlation section ─────────────────────────────────────────────── */
  .corr-intro-box { background:#fff; border:1px solid #e5e7eb; border-radius:10px; padding:18px 22px; margin-bottom:20px; line-height:1.75; box-shadow:0 1px 4px rgba(0,0,0,.06); }
  .corr-strength-legend { display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }
  .corr-str-badge  { font-size:0.74rem; font-weight:700; padding:3px 10px; border-radius:20px; white-space:nowrap; }
  .corr-r-badge    { font-size:0.78rem; font-weight:800; padding:3px 10px; border-radius:20px; white-space:nowrap; }
  .corr-n          { font-size:0.76rem; color:#9ca3af; padding:3px 6px; }
  .p-sig  { font-size:0.74rem; font-weight:700; padding:3px 10px; border-radius:20px; white-space:nowrap; }
  .p-high { background:#d1fae5; color:#065f46; }
  .p-mid  { background:#fef9c3; color:#a16207; }
  .p-no   { background:#fee2e2; color:#b91c1c; }
  /* heatmaps side-by-side */
  .corr-heatmap-row  { display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-bottom:24px; }
  .corr-heatmap-card { background:#fff; border:1px solid #e5e7eb; border-radius:12px; padding:18px; box-shadow:0 1px 4px rgba(0,0,0,.06); }
  .corr-hm-title  { font-size:1rem; font-weight:800; color:#1a237e; margin-bottom:6px; }
  .corr-hm-sub    { font-weight:400; color:#6b7280; font-size:0.85rem; }
  .corr-hm-note   { font-size:0.82rem; color:#6b7280; margin-top:8px; }
  .corr-heatmap-card img, .corr-pairplot-wrap img { width:100%; height:auto; border-radius:6px; }
  /* pairplot */
  .corr-pairplot-wrap { background:#fff; border:1px solid #e5e7eb; border-radius:12px; overflow:hidden; box-shadow:0 1px 4px rgba(0,0,0,.06); margin-bottom:24px; }
  /* table */
  .corr-section-sub { font-size:1rem; font-weight:700; color:#374151; margin:28px 0 12px; padding-left:10px; border-left:3px solid #3b82d4; }
  .corr-table-wrap { background:#fff; border:1px solid #e5e7eb; border-radius:10px; overflow:hidden; box-shadow:0 1px 4px rgba(0,0,0,.06); overflow-x:auto; margin-bottom:28px; }
  .corr-table { border-collapse:collapse; width:100%; font-size:0.86rem; min-width:680px; }
  .corr-table thead th { background:#1a237e; color:#fff; padding:10px 14px; text-align:left; white-space:nowrap; }
  .corr-table tbody td { padding:9px 14px; border-top:1px solid #e5e7eb; vertical-align:middle; }
  .corr-row-alt td { background:#f9fafb; }
  /* scatter cards */
  .corr-scatter-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(440px,1fr)); gap:22px; }
  .corr-scatter-card { background:#fff; border:1px solid #e5e7eb; border-radius:12px; padding:18px; box-shadow:0 1px 4px rgba(0,0,0,.06); display:flex; flex-direction:column; gap:10px; }
  .corr-scatter-header { display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px; }
  .corr-scatter-title  { font-size:1rem; font-weight:800; color:#1a237e; }
  .corr-scatter-badges { display:flex; flex-wrap:wrap; gap:6px; align-items:center; }
  .corr-scatter-card img { width:100%; height:auto; border-radius:6px; }
  .corr-interp { font-size:0.85rem; color:#4b5563; line-height:1.65; padding:10px 12px; background:#f8fafc; border-left:3px solid #6d28d9; border-radius:0 6px 6px 0; }
  @media (max-width:700px) {
    .corr-heatmap-row { grid-template-columns:1fr; }
    .corr-scatter-grid { grid-template-columns:1fr; }
  }
'''

report = report.replace('</style>', new_css + '</style>', 1)

# Insert before Key Statistics
marker = '  <div class="section-title">📊 Key Statistics at a Glance</div>'
report = report.replace(marker, corr_html + '\n\n' + marker, 1)

with open('tmdb_analysis_report.html', 'w', encoding='utf-8') as f:
    f.write(report)

print('Done. File size:', len(report), 'chars')
