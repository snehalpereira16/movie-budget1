with open('about_section.html', 'r', encoding='utf-8') as f:
    about_html = f.read()

with open('tmdb_analysis_report.html', 'r', encoding='utf-8') as f:
    report = f.read()

# 1. Inject CSS before </style>
new_css = '''
  /* ── About Data section ──────────────────────────────────────────────── */
  .about-desc-box { background:#fff; border:1px solid #e5e7eb; border-radius:10px; padding:20px 24px; margin-bottom:18px; box-shadow:0 1px 4px rgba(0,0,0,.06); line-height:1.75; }
  .about-desc-box code { background:#f1f5f9; color:#6d28d9; border-radius:4px; padding:1px 5px; font-size:0.85em; }
  .legend-row { display:flex; align-items:center; gap:10px; margin-bottom:12px; flex-wrap:wrap; }
  .legend-chip { font-size:0.8rem; font-weight:600; padding:3px 10px; border-radius:20px; }
  /* data preview table wrapper: outer box has max-height for scroll */
  .data-table-wrap { background:#fff; border:1px solid #e5e7eb; border-radius:10px; overflow:hidden; box-shadow:0 1px 4px rgba(0,0,0,.06); margin-bottom:8px; }
  .data-table-scroll { overflow-x:auto; }
  .data-preview-table { border-collapse:collapse; min-width:100%; font-size:0.82rem; }
  .data-preview-table thead th { background:#1a237e; color:#fff; padding:0; white-space:nowrap; vertical-align:top; min-width:130px; }
  .data-preview-table thead th .col-name { padding:8px 10px 2px; font-weight:700; font-size:0.82rem; }
  .data-preview-table thead th .col-badge { padding:2px 10px 7px; font-size:0.7rem; font-weight:600; border-radius:4px; display:inline-block; margin:0 10px 6px; }
  /* sticky first 7 rows */
  .data-preview-table tbody { display:block; max-height:none; }
  .data-table-scroll { position:relative; }
  /* fixed 7 rows + scrollable remainder in a single tbody using JS */
  .data-preview-table td { padding:7px 10px; border-top:1px solid #e5e7eb; white-space:nowrap; max-width:200px; overflow:hidden; text-overflow:ellipsis; }
  .data-preview-table tr:nth-child(even) td { background:#f7f8fa; }
  .cell-unique      { color:#6d28d9; }
  .cell-numerical   { color:#0369a1; }
  .cell-categorical { color:#065f46; }
  /* scrollable rows section */
  .scroll-tbody-wrap { max-height:160px; overflow-y:auto; border-top:2px dashed #d1d5db; }
  .scroll-tbody-wrap table { border-collapse:collapse; min-width:100%; font-size:0.82rem; }
  /* column reference table */
  .col-ref-wrap { background:#fff; border:1px solid #e5e7eb; border-radius:10px; overflow:hidden; box-shadow:0 1px 4px rgba(0,0,0,.06); overflow-x:auto; }
  .col-ref-table { border-collapse:collapse; width:100%; font-size:0.86rem; }
  .col-ref-table thead th { background:#374151; color:#fff; padding:9px 14px; text-align:left; }
  .col-ref-table tbody td { padding:8px 14px; border-top:1px solid #e5e7eb; vertical-align:top; }
  .col-ref-table tbody tr:nth-child(even) td { background:#f9fafb; }
  .badge { font-size:0.74rem; font-weight:700; padding:2px 9px; border-radius:20px; display:inline-block; }
'''

report = report.replace('</style>', new_css + '</style>', 1)

# 2. Insert About Data section right before the first section-title (Key Statistics)
marker = '  <div class="section-title">📊 Key Statistics at a Glance</div>'
report = report.replace(marker, about_html + '\n\n' + marker, 1)

with open('tmdb_analysis_report.html', 'w', encoding='utf-8') as f:
    f.write(report)

print('Done. File size:', len(report), 'chars')
