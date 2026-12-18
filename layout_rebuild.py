import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

with open('tmdb_analysis_report.html', 'r', encoding='utf-8') as f:
    src = f.read()

# ── Step 1: Add IDs to section-titles that don't have one ────────────────────
id_map = {
    'Key Statistics at a Glance': 'key-statistics',
    'Genre Analysis':              'genre-analysis',
    'Production Over Time':        'production-time',
    'Ratings &amp; Runtime':       'ratings-runtime',
    'Ratings & Runtime':           'ratings-runtime',
    'Financial Performance':       'financial',
    'People: Directors &amp; Actors': 'people',
    'People: Directors & Actors':  'people',
    'Top Movies Tables':           'top-movies',
}

def add_id(m):
    inner = m.group(1).strip()
    for key, sid in id_map.items():
        if key in inner:
            return f'<div class="section-title" id="{sid}">{inner}</div>'
    return m.group(0)

src = re.sub(r'<div class="section-title">([\s\S]*?)</div>', add_id, src)

# ── Step 2: Extract everything between <body> and </body> ────────────────────
body_match = re.search(r'<body>([\s\S]*)</body>', src)
body_inner = body_match.group(1)

# separate <header>…</header>, <div class="container">…</div>, <footer>…</footer>
header_match    = re.search(r'(<header>[\s\S]*?</header>)', body_inner)
container_match = re.search(r'(<div class="container">[\s\S]*?</div>\s*\n\s*<footer>)', body_inner)
footer_match    = re.search(r'(<footer>[\s\S]*?</footer>)', body_inner)

header_html    = header_match.group(1) if header_match else ''
footer_html    = footer_match.group(1) if footer_match else ''
# container content = everything between <div class="container"> and </div> before footer
cont_match = re.search(r'<div class="container">([\s\S]*?)</div>\s*\n\s*<footer>', body_inner)
center_content = cont_match.group(1) if cont_match else body_inner

# ── Step 3: Build navigation items ───────────────────────────────────────────
nav_sections = [
    ('about-data',       '📋', 'About the Data'),
    ('data-cleaning',    '🧹', 'Data Cleaning'),
    ('data-distribution','📊', 'Distribution'),
    ('data-correlation', '🔗', 'Correlation'),
    ('key-statistics',   '🔢', 'Key Statistics'),
    ('genre-analysis',   '🎭', 'Genre Analysis'),
    ('production-time',  '📅', 'Production Time'),
    ('ratings-runtime',  '⭐', 'Ratings & Runtime'),
    ('financial',        '💰', 'Financials'),
    ('people',           '🎬', 'People'),
    ('top-movies',       '🏆', 'Top Movies'),
]

nav_items = ''
for sid, icon, label in nav_sections:
    nav_items += f'''
    <li>
      <a href="#{sid}" class="nav-link" data-section="{sid}">
        <span class="nav-icon">{icon}</span>
        <span class="nav-text">{label}</span>
      </a>
    </li>'''

# ── Step 4: Build right panel ────────────────────────────────────────────────
right_panel = '''
<div class="right-panel" id="right-panel">

  <div class="rp-block">
    <div class="rp-title">📍 On This Page</div>
    <div class="rp-toc" id="rp-toc">
      <!-- filled by JS from active section -->
      <div class="rp-toc-placeholder">Scroll into a section to see sub-items.</div>
    </div>
  </div>

  <div class="rp-block">
    <div class="rp-title">🔍 Search</div>
    <input type="text" id="rp-search" class="rp-search-input" placeholder="Search sections…" oninput="rpSearch(this.value)"/>
    <div id="rp-search-results" class="rp-search-results"></div>
  </div>

  <div class="rp-block">
    <div class="rp-title">🎨 Appearance</div>
    <div class="rp-row">
      <label class="rp-label">Font size</label>
      <div class="rp-btn-group">
        <button onclick="changeFontSize(-1)" class="rp-btn">A−</button>
        <button onclick="changeFontSize(1)"  class="rp-btn">A+</button>
      </div>
    </div>
    <div class="rp-row" style="margin-top:8px;">
      <label class="rp-label">Theme</label>
      <div class="rp-btn-group">
        <button onclick="setTheme('light')" class="rp-btn" id="btn-light">☀ Light</button>
        <button onclick="setTheme('dark')"  class="rp-btn" id="btn-dark">🌙 Dark</button>
      </div>
    </div>
  </div>

  <div class="rp-block">
    <div class="rp-title">📌 Quick Stats</div>
    <div class="rp-stat-list">
      <div class="rp-stat-row"><span>Total Movies</span><strong>4,803</strong></div>
      <div class="rp-stat-row"><span>Avg Rating</span><strong>6.09 / 10</strong></div>
      <div class="rp-stat-row"><span>Avg Budget</span><strong>$37 M</strong></div>
      <div class="rp-stat-row"><span>Avg Revenue</span><strong>$117 M</strong></div>
      <div class="rp-stat-row"><span>Avg Runtime</span><strong>107 min</strong></div>
      <div class="rp-stat-row"><span>Languages</span><strong>37</strong></div>
      <div class="rp-stat-row"><span>Genres</span><strong>20</strong></div>
      <div class="rp-stat-row"><span>Directors</span><strong>2,349</strong></div>
    </div>
  </div>

  <div class="rp-block">
    <div class="rp-title">📥 Export</div>
    <button onclick="window.print()" class="rp-export-btn">🖨 Print / Save PDF</button>
  </div>

</div>
'''

# ── Step 5: JavaScript ────────────────────────────────────────────────────────
js = '''
<script>
// ── Active nav tracking ───────────────────────────────────────────────────────
const navLinks = document.querySelectorAll('.nav-link');
const sections = document.querySelectorAll('.section-title[id]');

function setActive(id) {
  navLinks.forEach(a => {
    a.classList.toggle('nav-active', a.dataset.section === id);
  });
}

const observer = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) setActive(e.target.id);
  });
}, { rootMargin: '-20% 0px -70% 0px', threshold: 0 });

sections.forEach(s => observer.observe(s));

navLinks.forEach(a => {
  a.addEventListener('click', e => {
    e.preventDefault();
    const target = document.getElementById(a.dataset.section);
    if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
});

// ── Right panel search ────────────────────────────────────────────────────────
function rpSearch(q) {
  const res = document.getElementById('rp-search-results');
  if (!q.trim()) { res.innerHTML = ''; return; }
  const matches = [];
  sections.forEach(s => {
    const txt = s.textContent.toLowerCase();
    const id  = s.id;
    const title = s.textContent.trim();
    if (txt.includes(q.toLowerCase())) matches.push({ id, title });
    // also search nearby content
    let next = s.nextElementSibling;
    for (let i=0; i<3 && next; i++, next=next.nextElementSibling) {
      if (next.textContent.toLowerCase().includes(q.toLowerCase())) {
        if (!matches.find(m => m.id === id)) matches.push({ id, title });
        break;
      }
    }
  });
  if (matches.length === 0) {
    res.innerHTML = '<div class="rp-no-match">No results found.</div>';
  } else {
    res.innerHTML = matches.map(m =>
      `<a href="#${m.id}" class="rp-result-link" onclick="document.getElementById('${m.id}').scrollIntoView({behavior:'smooth'})">${m.title}</a>`
    ).join('');
  }
}

// ── Font size ─────────────────────────────────────────────────────────────────
let fontSize = 15;
function changeFontSize(delta) {
  fontSize = Math.min(20, Math.max(12, fontSize + delta));
  document.getElementById('center-panel').style.fontSize = fontSize + 'px';
}

// ── Theme ─────────────────────────────────────────────────────────────────────
function setTheme(theme) {
  document.body.setAttribute('data-theme', theme);
  document.getElementById('btn-light').classList.toggle('rp-btn-active', theme==='light');
  document.getElementById('btn-dark').classList.toggle('rp-btn-active', theme==='dark');
  localStorage.setItem('tmdb-theme', theme);
}
// restore theme
(function(){ const t=localStorage.getItem('tmdb-theme'); if(t) setTheme(t); })();

// ── Progress bar ──────────────────────────────────────────────────────────────
window.addEventListener('scroll', () => {
  const cp = document.getElementById('center-panel');
  const scrolled = cp.scrollTop;
  const total = cp.scrollHeight - cp.clientHeight;
  const pct = total > 0 ? (scrolled / total) * 100 : 0;
  document.getElementById('progress-bar').style.width = pct + '%';
}, { passive: true });

// Hook scroll on center-panel too
document.getElementById('center-panel').addEventListener('scroll', () => {
  const cp = document.getElementById('center-panel');
  const scrolled = cp.scrollTop;
  const total = cp.scrollHeight - cp.clientHeight;
  const pct = total > 0 ? (scrolled / total) * 100 : 0;
  document.getElementById('progress-bar').style.width = pct + '%';

  // update active nav from center-panel scroll
  let current = null;
  sections.forEach(s => {
    const rect = s.getBoundingClientRect();
    if (rect.top < window.innerHeight * 0.4) current = s.id;
  });
  if (current) setActive(current);
}, { passive: true });
</script>
'''

# ── Step 6: New CSS ───────────────────────────────────────────────────────────
layout_css = '''
  /* ── 3-Panel Layout ──────────────────────────────────────────────────── */
  html, body { height: 100%; overflow: hidden; }
  body { display: flex; flex-direction: column; }

  /* dark theme overrides */
  [data-theme="dark"] { --bg:#0f172a; --surface:#1e293b; --border:#334155; --text:#e2e8f0; --muted:#94a3b8; --accent:#60a5fa; }
  [data-theme="dark"] body  { background:var(--bg); color:var(--text); }
  [data-theme="dark"] .left-panel  { background:#0f172a; border-color:#334155; }
  [data-theme="dark"] .right-panel { background:#0f172a; border-color:#334155; }
  [data-theme="dark"] .nav-link    { color:#94a3b8; }
  [data-theme="dark"] .nav-link:hover, [data-theme="dark"] .nav-link.nav-active { background:#1e293b; color:#60a5fa; }
  [data-theme="dark"] .rp-block    { border-color:#334155; }
  [data-theme="dark"] .rp-title    { color:#60a5fa; border-color:#334155; }
  [data-theme="dark"] .rp-stat-row { border-color:#334155; color:#94a3b8; }
  [data-theme="dark"] .rp-stat-row strong { color:#e2e8f0; }
  [data-theme="dark"] .rp-btn      { background:#1e293b; color:#94a3b8; border-color:#334155; }
  [data-theme="dark"] .rp-search-input { background:#1e293b; color:#e2e8f0; border-color:#334155; }
  [data-theme="dark"] header        { background:#0c1445; }
  [data-theme="dark"] .center-panel-inner { background:#0f172a; }

  /* top bar */
  .top-bar {
    background: #1a237e; color: #fff;
    padding: 0 20px;
    height: 54px;
    display: flex; align-items: center; justify-content: space-between;
    flex-shrink: 0; z-index: 100;
    box-shadow: 0 2px 8px rgba(0,0,0,.18);
  }
  .top-bar-title { font-size: 1.1rem; font-weight: 800; letter-spacing: 0.3px; }
  .top-bar-sub   { font-size: 0.78rem; opacity: 0.75; margin-left: 12px; }
  .progress-wrap { height: 3px; background: #e5e7eb; flex-shrink: 0; }
  #progress-bar  { height: 3px; background: #3b82d4; width: 0%; transition: width .1s linear; }

  /* 3-panel row */
  .panels-row {
    display: flex;
    flex: 1;
    overflow: hidden;
    height: calc(100vh - 57px);
  }

  /* LEFT PANEL */
  .left-panel {
    width: 20%;
    min-width: 190px;
    max-width: 260px;
    background: #fff;
    border-right: 1px solid #e5e7eb;
    overflow-y: auto;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
  }
  .left-panel-header {
    padding: 18px 16px 10px;
    font-size: 0.72rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #9ca3af;
    border-bottom: 1px solid #e5e7eb;
    flex-shrink: 0;
  }
  .nav-list { list-style: none; padding: 8px 0; flex: 1; }
  .nav-link {
    display: flex; align-items: center; gap: 10px;
    padding: 9px 18px;
    color: #374151;
    text-decoration: none;
    font-size: 0.88rem;
    font-weight: 500;
    border-left: 3px solid transparent;
    transition: background .15s, color .15s, border-color .15s;
  }
  .nav-link:hover  { background: #f1f5f9; color: #1a237e; border-left-color: #c7d2fe; }
  .nav-link.nav-active { background: #e8eaf6; color: #1a237e; font-weight: 700; border-left-color: #3b82d4; }
  .nav-icon { font-size: 1rem; width: 20px; text-align: center; flex-shrink: 0; }
  .nav-text { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .nav-divider { height: 1px; background: #e5e7eb; margin: 6px 12px; }
  .left-panel-footer {
    padding: 12px 16px;
    font-size: 0.72rem;
    color: #9ca3af;
    border-top: 1px solid #e5e7eb;
    flex-shrink: 0;
    text-align: center;
  }

  /* CENTER PANEL */
  #center-panel {
    flex: 1;
    overflow-y: auto;
    background: #f4f6fb;
    min-width: 0;
  }
  .center-panel-inner {
    max-width: 900px;
    margin: 0 auto;
    padding: 32px 28px 80px;
  }

  /* RIGHT PANEL */
  .right-panel {
    width: 20%;
    min-width: 200px;
    max-width: 280px;
    background: #fff;
    border-left: 1px solid #e5e7eb;
    overflow-y: auto;
    flex-shrink: 0;
    padding: 16px 14px;
    display: flex;
    flex-direction: column;
    gap: 0;
  }
  .rp-block { border-bottom: 1px solid #e5e7eb; padding: 14px 0; }
  .rp-block:last-child { border-bottom: none; }
  .rp-title { font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.8px; color: #6b7280; margin-bottom: 10px; padding-bottom: 6px; border-bottom: 1px solid #e5e7eb; }
  .rp-toc-placeholder { font-size: 0.78rem; color: #9ca3af; font-style: italic; }
  .rp-search-input { width: 100%; padding: 7px 10px; border: 1px solid #e5e7eb; border-radius: 6px; font-size: 0.84rem; outline: none; background: #f9fafb; }
  .rp-search-input:focus { border-color: #3b82d4; background: #fff; }
  .rp-search-results { margin-top: 8px; display: flex; flex-direction: column; gap: 4px; }
  .rp-result-link { font-size: 0.82rem; color: #1a237e; text-decoration: none; padding: 4px 8px; border-radius: 5px; background: #e8eaf6; }
  .rp-result-link:hover { background: #c7d2fe; }
  .rp-no-match { font-size: 0.8rem; color: #9ca3af; }
  .rp-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .rp-label { font-size: 0.82rem; color: #374151; }
  .rp-btn-group { display: flex; gap: 4px; }
  .rp-btn { padding: 5px 10px; border: 1px solid #e5e7eb; border-radius: 5px; background: #f9fafb; font-size: 0.8rem; cursor: pointer; transition: background .15s; }
  .rp-btn:hover { background: #e8eaf6; }
  .rp-btn-active { background: #1a237e !important; color: #fff !important; border-color: #1a237e !important; }
  .rp-stat-list { display: flex; flex-direction: column; }
  .rp-stat-row { display: flex; justify-content: space-between; align-items: center; padding: 5px 0; border-bottom: 1px solid #f3f4f6; font-size: 0.82rem; color: #6b7280; }
  .rp-stat-row strong { color: #1a237e; font-weight: 700; }
  .rp-export-btn { width: 100%; padding: 8px; border: 1px solid #e5e7eb; border-radius: 7px; background: #f1f5f9; font-size: 0.84rem; cursor: pointer; font-weight: 600; color: #1a237e; transition: background .15s; }
  .rp-export-btn:hover { background: #e8eaf6; }

  /* remove old container styles / override */
  .container { max-width: none; margin: 0; padding: 0; }

  /* print — full width */
  @media print {
    .left-panel, .right-panel, .top-bar, .progress-wrap { display: none !important; }
    html, body { overflow: visible !important; height: auto !important; }
    #center-panel { overflow: visible !important; height: auto !important; }
    .panels-row { height: auto !important; overflow: visible !important; }
  }
  /* mobile fallback */
  @media (max-width: 900px) {
    .left-panel, .right-panel { display: none; }
    #center-panel { width: 100%; }
  }
'''

# ── Step 7: Assemble ──────────────────────────────────────────────────────────
# extract old <style>…</style>
style_match = re.search(r'(<style>[\s\S]*?</style>)', src)
old_style   = style_match.group(1) if style_match else ''
new_style   = old_style.replace('</style>', layout_css + '\n</style>', 1)

# extract everything before </head>
head_end = src.find('</head>')
head_part = src[:head_end]
head_part = head_part.replace(old_style, new_style)

new_html = head_part + '''</head>
<body>

<!-- TOP BAR -->
<div class="top-bar">
  <div style="display:flex;align-items:center;gap:0;">
    <span class="top-bar-title">🎬 TMDB 5000 Movies</span>
    <span class="top-bar-sub">Data Analysis Report</span>
  </div>
  <div style="font-size:0.78rem;opacity:0.7;">4,803 movies · TMDB dataset</div>
</div>
<div class="progress-wrap"><div id="progress-bar"></div></div>

<!-- 3-PANEL ROW -->
<div class="panels-row">

  <!-- LEFT PANEL: Navigation -->
  <nav class="left-panel">
    <div class="left-panel-header">Contents</div>
    <ul class="nav-list">
      <li class="nav-divider-label" style="padding:8px 18px 2px;font-size:0.68rem;color:#9ca3af;text-transform:uppercase;letter-spacing:0.8px;">Data</li>
''' + nav_items + '''
    </ul>
    <div class="left-panel-footer">TMDB 5000 · IBM Bob</div>
  </nav>

  <!-- CENTER PANEL: Content -->
  <main id="center-panel">
    <div class="center-panel-inner">
''' + center_content + '''
    </div>
  </main>

  <!-- RIGHT PANEL: Controls -->
''' + right_panel + '''

</div><!-- end panels-row -->

''' + js + '''
</body>
</html>'''

with open('tmdb_analysis_report.html', 'w', encoding='utf-8') as f:
    f.write(new_html)

print('Done. File size:', len(new_html), 'chars')
# verify sections
ids = ['about-data','data-cleaning','data-distribution','data-correlation',
       'key-statistics','genre-analysis','production-time','ratings-runtime','financial','people','top-movies']
for sid in ids:
    found = f'id="{sid}"' in new_html
    print(f'  {sid}: {"OK" if found else "MISSING"}')
