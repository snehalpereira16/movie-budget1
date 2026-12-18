import json

with open('cleaning_result.json') as f:
    res = json.load(f)

b = res['before']
a = res['after']

# ── helpers ───────────────────────────────────────────────────────────────────
def pill(text, color, bg):
    return f'<span class="cpill" style="background:{bg};color:{color};">{text}</span>'

def badge_fixed():  return pill('Fixed', '#065f46', '#d1fae5')
def badge_kept():   return pill('Kept / Noted', '#92400e', '#fef3c7')
def badge_ok():     return pill('No Issue', '#1e3a5f', '#dbeafe')

def chg(before, after, fmt='{}'):
    b_str = fmt.format(before)
    a_str = fmt.format(after)
    arrow = '→'
    color = '#dc2626' if before != after else '#6b7280'
    return f'<span class="chg-before">{b_str}</span> <span class="chg-arrow" style="color:{color};">{arrow}</span> <span class="chg-after">{a_str}</span>'

# ── summary bar items ─────────────────────────────────────────────────────────
def sum_card(icon, num, label, color, bg):
    return f'''<div class="cln-sum-card" style="border-left:4px solid {color};background:{bg};">
  <div class="cln-sum-icon">{icon}</div>
  <div class="cln-sum-num" style="color:{color};">{num}</div>
  <div class="cln-sum-lbl">{label}</div>
</div>'''

section = f'''
  <!-- ══ DATA CLEANING SECTION ═══════════════════════════════════════════ -->
  <div class="section-title" id="data-cleaning">🧹 Data Cleaning</div>

  <div class="cln-intro-box">
    <p>A systematic audit was performed on all 22 columns across <strong>4,803 rows</strong>.
    Eight distinct data quality issues were identified and resolved.
    No rows were dropped — all corrections were made in-place through targeted transformations.
    The table below documents every issue found, the action taken, and the before/after count.</p>
  </div>

  <!-- Summary cards -->
  <div class="cln-sum-row">
    {sum_card("🔢", "8", "Issues Found", "#b45309", "#fef9c3")}
    {sum_card("✅", "8", "Issues Resolved", "#065f46", "#d1fae5")}
    {sum_card("🗑️", "0", "Rows Dropped", "#6b7280", "#f3f4f6")}
    {sum_card("📋", "4,803", "Rows Retained", "#1d4ed8", "#dbeafe")}
  </div>

  <!-- Main cleaning table -->
  <div class="cln-table-wrap">
    <table class="cln-table">
      <thead>
        <tr>
          <th style="width:36px;">#</th>
          <th style="width:160px;">Column(s)</th>
          <th style="width:230px;">Issue Found</th>
          <th>Action Taken</th>
          <th style="width:160px;">Before → After</th>
          <th style="width:90px;">Status</th>
        </tr>
      </thead>
      <tbody>

        <tr>
          <td class="cln-num">1</td>
          <td><code>release_date</code></td>
          <td>Stored as plain text string; 1 row had an unparseable / missing date.</td>
          <td>Converted to <code>datetime64</code> using <code>pd.to_datetime(errors='coerce')</code>. Extracted <code>release_year</code> as a new integer column. The 1 unparseable entry becomes <code>NaT</code>.</td>
          <td>{chg('str / 1 missing', 'datetime64 / 1 NaT')}</td>
          <td>{badge_fixed()}</td>
        </tr>

        <tr class="cln-row-alt">
          <td class="cln-num">2</td>
          <td><code>budget</code></td>
          <td><strong>{b['budget_zero']:,}</strong> movies have budget = 0. These are truly unknown values, not zero-budget productions.</td>
          <td>Replaced 0 with <code>NaN</code> so they are excluded from financial averages and comparisons rather than pulling figures down.</td>
          <td>{chg(f"{b['budget_zero']:,} zeros", f"{a['budget_nan']:,} NaN")}</td>
          <td>{badge_fixed()}</td>
        </tr>

        <tr>
          <td class="cln-num">3</td>
          <td><code>revenue</code></td>
          <td><strong>{b['revenue_zero']:,}</strong> movies have revenue = 0. Same pattern — data not available, not zero gross.</td>
          <td>Replaced 0 with <code>NaN</code> for the same reason as budget.</td>
          <td>{chg(f"{b['revenue_zero']:,} zeros", f"{a['revenue_nan']:,} NaN")}</td>
          <td>{badge_fixed()}</td>
        </tr>

        <tr class="cln-row-alt">
          <td class="cln-num">4</td>
          <td><code>budget</code> &amp; <code>revenue</code></td>
          <td><strong>{b['budget_tiny']} budget</strong> and <strong>{b['revenue_tiny']} revenue</strong> values were &gt; 0 but &lt; $1,000. These are almost certainly entered in <em>millions</em> (e.g. $25 meaning $25 M).</td>
          <td>Multiplied all values in range (0, 1 000) by 1,000,000 to restore to full dollar amounts.</td>
          <td>{chg(f"{b['budget_tiny']} tiny budgets", f"{a['budget_tiny']} tiny budgets")}<br/>
              {chg(f"{b['revenue_tiny']} tiny revenues", f"{a['revenue_tiny']} tiny revenues")}</td>
          <td>{badge_fixed()}</td>
        </tr>

        <tr>
          <td class="cln-num">5</td>
          <td><code>runtime</code></td>
          <td><strong>{b['runtime_zero']}</strong> movies have runtime = 0 min, which is physically impossible for a released film. Additionally 2 rows had a missing runtime.</td>
          <td>Replaced runtime = 0 with <code>NaN</code>. Combined with pre-existing 2 missing values, total NaN runtime becomes 37.</td>
          <td>{chg(f"{b['runtime_zero']} zeros + 2 NaN", f"0 zeros + {a['runtime_nan']} NaN")}</td>
          <td>{badge_fixed()}</td>
        </tr>

        <tr class="cln-row-alt">
          <td class="cln-num">6</td>
          <td><code>vote_average</code></td>
          <td><strong>{b['vote_zero_count']}</strong> movies have <code>vote_count = 0</code>, meaning no one ever voted. Their <code>vote_average</code> of 0.0 is a default placeholder, not a real rating.</td>
          <td>Set <code>vote_average</code> to <code>NaN</code> for all rows where <code>vote_count = 0</code>, so they are excluded from rating statistics.</td>
          <td>{chg(f"{b['vote_avg_zero']} false zeros", f"{a['vote_avg_nan']} NaN")}</td>
          <td>{badge_fixed()}</td>
        </tr>

        <tr>
          <td class="cln-num">7</td>
          <td><code>overview</code>, <code>tagline</code>, <code>homepage</code></td>
          <td><strong>3</strong> missing overviews, <strong>{b['missing_tagline']:,}</strong> missing taglines, and <strong>{b['missing_homepage']:,}</strong> missing homepages. These are optional descriptive fields.</td>
          <td>Filled all three with an empty string <code>""</code> rather than <code>NaN</code> so string operations (search, display) work without null-checks.</td>
          <td>{chg(f"3 / {b['missing_tagline']:,} / {b['missing_homepage']:,} NaN", f"0 / 0 / 0 NaN")}</td>
          <td>{badge_fixed()}</td>
        </tr>

        <tr class="cln-row-alt">
          <td class="cln-num">8</td>
          <td><code>title</code></td>
          <td><strong>3 duplicate titles</strong>: <em>Batman</em> (1966 &amp; 1989), <em>Out of the Blue</em> (1980 &amp; 2006), <em>The Host</em> (2006 &amp; 2013). Each has a different <code>id</code> and release year.</td>
          <td>Kept all rows — these are genuinely different movies that share a title. No deduplication needed; <code>id</code> uniquely identifies each record.</td>
          <td>{chg(f"3 duplicate titles", f"3 duplicate titles (retained)")}</td>
          <td>{badge_kept()}</td>
        </tr>

      </tbody>
    </table>
  </div>

  <!-- Columns with no issues -->
  <div class="cln-clean-box">
    <strong>✔ Columns with no issues:</strong>
    <span class="cln-col-chip">id</span>
    <span class="cln-col-chip">original_language</span>
    <span class="cln-col-chip">original_title</span>
    <span class="cln-col-chip">popularity</span>
    <span class="cln-col-chip">production_companies</span>
    <span class="cln-col-chip">production_countries</span>
    <span class="cln-col-chip">spoken_languages</span>
    <span class="cln-col-chip">status</span>
    <span class="cln-col-chip">genres</span>
    <span class="cln-col-chip">keywords</span>
    <span class="cln-col-chip">vote_count</span>
    <span class="cln-col-chip">cast</span>
    <span class="cln-col-chip">crew</span>
    — no transformation required.
  </div>

  <!-- ══ END DATA CLEANING ════════════════════════════════════════════════ -->
'''

with open('cleaning_section.html', 'w', encoding='utf-8') as f:
    f.write(section)

print('cleaning_section.html written — length:', len(section))
