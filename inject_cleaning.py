with open('cleaning_section.html', 'r', encoding='utf-8') as f:
    cleaning_html = f.read()

with open('tmdb_analysis_report.html', 'r', encoding='utf-8') as f:
    report = f.read()

# 1. Inject CSS before </style>
new_css = '''
  /* ── Data Cleaning section ───────────────────────────────────────────── */
  .cln-intro-box { background:#fff; border:1px solid #e5e7eb; border-radius:10px; padding:18px 22px; margin-bottom:20px; line-height:1.75; box-shadow:0 1px 4px rgba(0,0,0,.06); }
  .cln-sum-row   { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:14px; margin-bottom:22px; }
  .cln-sum-card  { border-radius:10px; padding:16px 14px 14px; display:flex; flex-direction:column; align-items:center; gap:2px; }
  .cln-sum-icon  { font-size:1.5rem; }
  .cln-sum-num   { font-size:1.7rem; font-weight:800; }
  .cln-sum-lbl   { font-size:0.78rem; color:#57606a; text-transform:uppercase; letter-spacing:0.4px; text-align:center; }
  .cln-table-wrap { background:#fff; border:1px solid #e5e7eb; border-radius:10px; overflow:hidden; box-shadow:0 1px 4px rgba(0,0,0,.06); overflow-x:auto; margin-bottom:20px; }
  .cln-table { border-collapse:collapse; width:100%; font-size:0.86rem; min-width:820px; }
  .cln-table thead th { background:#1a237e; color:#fff; padding:10px 14px; text-align:left; font-size:0.84rem; white-space:nowrap; }
  .cln-table tbody td { padding:10px 14px; border-top:1px solid #e5e7eb; vertical-align:top; line-height:1.6; }
  .cln-table code  { background:#f1f5f9; color:#6d28d9; border-radius:3px; padding:1px 5px; font-size:0.82em; }
  .cln-row-alt td  { background:#f9fafb; }
  .cln-num { font-weight:800; color:#9ca3af; text-align:center; }
  .cpill { font-size:0.74rem; font-weight:700; padding:2px 9px; border-radius:20px; display:inline-block; white-space:nowrap; }
  .chg-before { color:#dc2626; font-weight:600; }
  .chg-arrow  { font-weight:700; margin:0 3px; }
  .chg-after  { color:#16a34a; font-weight:600; }
  .cln-clean-box { background:#f0fdf4; border:1px solid #bbf7d0; border-radius:10px; padding:14px 18px; font-size:0.88rem; line-height:2; }
  .cln-col-chip  { background:#dcfce7; color:#15803d; border-radius:4px; padding:1px 8px; font-size:0.8rem; font-weight:600; margin:0 2px; white-space:nowrap; display:inline-block; }
'''

report = report.replace('</style>', new_css + '</style>', 1)

# 2. Insert cleaning section right before the Key Statistics section-title
marker = '  <div class="section-title">📊 Key Statistics at a Glance</div>'
report = report.replace(marker, cleaning_html + '\n\n' + marker, 1)

with open('tmdb_analysis_report.html', 'w', encoding='utf-8') as f:
    f.write(report)

print('Done. File size:', len(report), 'chars')
