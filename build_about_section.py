import pandas as pd
import json, html as html_lib

movies  = pd.read_csv('tmdb_5000_movies.csv')
credits = pd.read_csv('tmdb_5000_credits.csv')

df = movies.merge(credits, left_on='id', right_on='movie_id', how='left')
df = df.drop(columns=['movie_id','title_y'])
df = df.rename(columns={'title_x':'title'})

# ── Column classification ─────────────────────────────────────────────────────
# unique = serves as an ID/key, numerical = numeric dtype, categorical = text/enum
col_meta = {
    'budget':               ('numerical',    'Production budget of the movie in US dollars.'),
    'genres':               ('categorical',  'List of genres the movie belongs to (JSON array).'),
    'homepage':             ('categorical',  'Official website URL of the movie, if available.'),
    'id':                   ('unique',       'Unique TMDB identifier for each movie.'),
    'keywords':             ('categorical',  'Thematic keywords associated with the movie (JSON array).'),
    'original_language':    ('categorical',  'ISO 639-1 language code of the original production language.'),
    'original_title':       ('categorical',  'Title of the movie in its original language.'),
    'overview':             ('categorical',  'Short plot synopsis / description of the movie.'),
    'popularity':           ('numerical',    'TMDB popularity score based on views, votes, and engagement.'),
    'production_companies': ('categorical',  'Studios and companies that produced the movie (JSON array).'),
    'production_countries': ('categorical',  'Countries where the movie was produced (JSON array).'),
    'release_date':         ('categorical',  'Official theatrical release date (YYYY-MM-DD).'),
    'revenue':              ('numerical',    'Total worldwide box-office revenue in US dollars.'),
    'runtime':              ('numerical',    'Total runtime of the movie in minutes.'),
    'spoken_languages':     ('categorical',  'Languages spoken in the movie (JSON array).'),
    'status':               ('categorical',  'Current release status: Released, Post Production, Rumored.'),
    'tagline':              ('categorical',  'Official marketing tagline or slogan of the movie.'),
    'title':                ('unique',       'English display title of the movie.'),
    'vote_average':         ('numerical',    'Mean audience rating on TMDB, on a scale from 0 to 10.'),
    'vote_count':           ('numerical',    'Total number of user votes cast on TMDB.'),
    'cast':                 ('categorical',  'Top-billed cast members with character names (JSON array).'),
    'crew':                 ('categorical',  'Key crew members including director and writers (JSON array).'),
}

type_color = {
    'unique':      '#6d28d9',   # purple
    'numerical':   '#0369a1',   # blue
    'categorical': '#065f46',   # green
}
type_bg = {
    'unique':      '#ede9fe',
    'numerical':   '#e0f2fe',
    'categorical': '#d1fae5',
}
type_label = {
    'unique':      'Unique ID',
    'numerical':   'Numerical',
    'categorical': 'Categorical',
}

# ── 7 sample rows ─────────────────────────────────────────────────────────────
sample = df.head(20).copy()

# truncate long JSON-like cells for display
def truncate(val, n=55):
    s = str(val)
    return s[:n] + '…' if len(s) > n else s

columns = list(df.columns)
n_rows  = len(sample)

# ── Build header cells ────────────────────────────────────────────────────────
header_cells = ''
for col in columns:
    ctype, _ = col_meta.get(col, ('categorical', ''))
    color  = type_color[ctype]
    bg     = type_bg[ctype]
    label  = type_label[ctype]
    header_cells += f'''<th>
  <div class="col-name">{html_lib.escape(col)}</div>
  <div class="col-badge" style="background:{bg};color:{color};">{label}</div>
</th>\n'''

# ── Build data rows — split fixed (7) and scrollable (rest) ──────────────────
def build_rows(subset):
    rows = ''
    for _, row in subset.iterrows():
        rows += '<tr>'
        for col in columns:
            ctype, _ = col_meta.get(col, ('categorical', ''))
            val = truncate(row[col])
            rows += f'<td class="cell-{ctype}">{html_lib.escape(str(val))}</td>'
        rows += '</tr>\n'
    return rows

fixed_rows  = build_rows(sample.iloc[:7])
scroll_rows = build_rows(sample.iloc[7:])

# ── Column legend rows ────────────────────────────────────────────────────────
legend_rows = ''
for col in columns:
    ctype, desc = col_meta.get(col, ('categorical', ''))
    color  = type_color[ctype]
    bg     = type_bg[ctype]
    label  = type_label[ctype]
    dtype_str = str(df[col].dtype)
    legend_rows += f'''<tr>
  <td><strong>{html_lib.escape(col)}</strong></td>
  <td><span class="badge" style="background:{bg};color:{color};">{label}</span></td>
  <td style="color:#57606a;font-size:0.82rem;">{dtype_str}</td>
  <td style="color:#374151;">{html_lib.escape(desc)}</td>
</tr>\n'''

about_section = f'''
  <!-- ══ ABOUT DATA SECTION ══════════════════════════════════════════════ -->
  <div class="section-title" id="about-data">📋 About the Data</div>

  <div class="about-desc-box">
    <p><strong>Dataset: TMDB 5000 Movie Dataset</strong></p>
    <p style="margin-top:6px;">This dataset contains metadata for <strong>4,803 movies</strong> sourced from
    <em>The Movie Database (TMDB)</em>, one of the world's largest community-built movie and TV databases.
    The data covers films released between <strong>1916 and 2017</strong> and includes two joined files:
    <code>tmdb_5000_movies.csv</code> (movie attributes) and <code>tmdb_5000_credits.csv</code> (cast &amp; crew).
    It is widely used for recommendation systems, NLP, and exploratory data analysis.
    After merging, the combined dataset has <strong>22 columns</strong> spanning financial figures,
    audience ratings, genre metadata, production details, and people information.</p>
  </div>

  <!-- Legend -->
  <div class="legend-row">
    <span class="legend-chip" style="background:#ede9fe;color:#6d28d9;">&#9632; Unique ID</span>
    <span class="legend-chip" style="background:#e0f2fe;color:#0369a1;">&#9632; Numerical</span>
    <span class="legend-chip" style="background:#d1fae5;color:#065f46;">&#9632; Categorical</span>
    <span style="font-size:0.8rem;color:#9ca3af;margin-left:8px;">First 7 rows fixed · scroll to see more</span>
  </div>

  <!-- Data table: fixed top 7 rows + scrollable remainder -->
  <div class="data-table-wrap">
    <div class="data-table-scroll">
      <!-- Fixed 7 rows -->
      <table class="data-preview-table">
        <thead>
          <tr>{header_cells}</tr>
        </thead>
        <tbody>
          {fixed_rows}
        </tbody>
      </table>
      <!-- Scrollable remaining rows -->
      <div class="scroll-tbody-wrap">
        <table class="data-preview-table">
          <tbody>
            {scroll_rows}
          </tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- Column descriptions -->
  <div class="section-title" style="font-size:1.05rem;margin-top:36px;">🗂 Column Reference</div>
  <div class="col-ref-wrap">
    <table class="col-ref-table">
      <thead>
        <tr>
          <th style="width:160px;">Column</th>
          <th style="width:110px;">Type</th>
          <th style="width:90px;">Dtype</th>
          <th>Description</th>
        </tr>
      </thead>
      <tbody>
        {legend_rows}
      </tbody>
    </table>
  </div>
  <!-- ══ END ABOUT DATA ═══════════════════════════════════════════════════ -->
'''

with open('about_section.html', 'w', encoding='utf-8') as f:
    f.write(about_section)

print('about_section.html written — length:', len(about_section))
