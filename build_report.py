import json

with open('analysis_result.json', 'r') as f:
    result = json.load(f)

s = result['stats']
charts = result['charts']

def stat_card(value, label, sub=''):
    return f"""
<div class="stat-card">
  <div class="stat-value">{value}</div>
  <div class="stat-label">{label}</div>
  {'<div class="stat-sub">' + sub + '</div>' if sub else ''}
</div>"""

def chart_section(title, chart_key, desc=''):
    b64 = charts[chart_key]
    return f"""
<div class="chart-block">
  <h3>{title}</h3>
  {'<p class="chart-desc">' + desc + '</p>' if desc else ''}
  <img src="data:image/png;base64,{b64}" alt="{title}" />
</div>"""

top_rated_rows = ''.join(
    f"<tr><td>{r['title']}</td><td>{r['vote_average']:.1f}</td><td>{int(r['vote_count']):,}</td></tr>"
    for r in result['top_rated']
)

top_rev_rows = ''.join(
    f"<tr><td>{r['title']}</td><td>${r['revenue_clean']/1e9:.2f}B</td></tr>"
    for r in result['top_revenue']
)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>TMDB 5000 Movies — Data Analysis Report</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, "Segoe UI", system-ui, sans-serif; background: #f4f6fb; color: #1f2328; font-size: 15px; line-height: 1.6; }}
  header {{ background: #1a237e; color: #fff; padding: 36px 24px 28px; text-align: center; }}
  header h1 {{ font-size: 2rem; letter-spacing: 0.5px; }}
  header p  {{ margin-top: 6px; opacity: 0.82; font-size: 1rem; }}
  .container {{ max-width: 1060px; margin: 0 auto; padding: 32px 20px 60px; }}
  .section-title {{ font-size: 1.3rem; font-weight: 700; color: #1a237e; border-left: 4px solid #3b82d4; padding-left: 12px; margin: 42px 0 18px; }}
  /* stat cards */
  .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 16px; }}
  .stat-card {{ background: #fff; border: 1px solid #e5e7eb; border-radius: 10px; padding: 22px 16px 18px; text-align: center; box-shadow: 0 1px 4px rgba(0,0,0,.06); }}
  .stat-value {{ font-size: 1.9rem; font-weight: 800; color: #1a237e; }}
  .stat-label {{ font-size: 0.82rem; color: #57606a; margin-top: 4px; text-transform: uppercase; letter-spacing: 0.5px; }}
  .stat-sub   {{ font-size: 0.78rem; color: #9ca3af; margin-top: 2px; }}
  /* charts */
  .charts-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 24px; }}
  .chart-block {{ background: #fff; border: 1px solid #e5e7eb; border-radius: 10px; padding: 20px; box-shadow: 0 1px 4px rgba(0,0,0,.06); }}
  .chart-block h3 {{ font-size: 1rem; font-weight: 700; margin-bottom: 10px; color: #1f2328; }}
  .chart-block img {{ width: 100%; height: auto; display: block; border-radius: 6px; }}
  .chart-desc {{ font-size: 0.84rem; color: #57606a; margin-bottom: 10px; }}
  /* tables */
  .tables-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; border: 1px solid #e5e7eb; border-radius: 10px; overflow: hidden; box-shadow: 0 1px 4px rgba(0,0,0,.06); }}
  thead th {{ background: #1a237e; color: #fff; padding: 10px 14px; text-align: left; font-size: 0.85rem; }}
  tbody tr:nth-child(even) {{ background: #f7f8fa; }}
  tbody td {{ padding: 9px 14px; font-size: 0.88rem; border-top: 1px solid #e5e7eb; }}
  .insight-box {{ background: #e8eaf6; border-left: 4px solid #3b82d4; border-radius: 8px; padding: 16px 20px; margin: 24px 0; font-size: 0.93rem; color: #1a237e; }}
  .insight-box ul {{ margin-top: 8px; padding-left: 18px; }}
  .insight-box li {{ margin: 4px 0; color: #1f2328; }}
  footer {{ text-align: center; font-size: 12px; color: #9ca3af; border-top: 1px solid #e5e7eb; padding: 20px; margin-top: 40px; }}
  @media (max-width: 700px) {{
    .charts-grid, .tables-grid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>

<header>
  <h1>🎬 TMDB 5000 Movies — Data Analysis Report</h1>
  <p>Exploratory analysis of 4,803 movies from The Movie Database (TMDB)</p>
</header>

<div class="container">

  <div class="section-title">📊 Key Statistics at a Glance</div>
  <div class="stats-grid">
    {stat_card(f"{s['total_movies']:,}", "Total Movies")}
    {stat_card(f"{s['avg_rating']}", "Avg Rating", "out of 10")}
    {stat_card(f"${s['avg_budget_m']}M", "Avg Budget", "USD millions")}
    {stat_card(f"${s['avg_revenue_m']}M", "Avg Revenue", "USD millions")}
    {stat_card(f"{s['avg_runtime']} min", "Avg Runtime")}
    {stat_card(s['unique_genres'], "Genres")}
    {stat_card(s['unique_languages'], "Languages")}
    {stat_card(f"{s['unique_directors']:,}", "Directors")}
  </div>

  <div class="insight-box">
    <strong>Key Insights</strong>
    <ul>
      <li>Average movie revenue ($117M) is <strong>3× the average budget ($37M)</strong>, indicating strong overall returns.</li>
      <li><strong>Drama, Comedy and Thriller</strong> are the three most produced genres in the dataset.</li>
      <li>Most movies score between <strong>6–7 out of 10</strong>, showing a right-skewed audience satisfaction distribution.</li>
      <li>English-language films dominate production, but <strong>37 different languages</strong> are represented.</li>
      <li>Movie production surged significantly from the <strong>early 2000s</strong> onwards.</li>
    </ul>
  </div>

  <div class="section-title">🎭 Genre Analysis</div>
  <div class="charts-grid">
    {chart_section("Genre Popularity", "genre_popularity", "Number of movies per genre across the full dataset.")}
    {chart_section("Average Rating by Genre", "genre_avg_rating", "Which genres tend to score highest with audiences.")}
  </div>

  <div class="section-title">📅 Production Over Time</div>
  <div class="charts-grid">
    {chart_section("Movies Released Per Year", "movies_per_year", "Annual movie production trends from 1990 to 2017.")}
    {chart_section("Original Language Distribution", "language_dist", "Top 10 languages movies were originally produced in.")}
  </div>

  <div class="section-title">⭐ Ratings & Runtime</div>
  <div class="charts-grid">
    {chart_section("Vote Average Distribution", "rating_dist", "How audience ratings are distributed across all movies.")}
    {chart_section("Runtime Distribution", "runtime_dist", "How long movies typically run, in minutes.")}
  </div>

  <div class="section-title">💰 Financial Performance</div>
  <div class="charts-grid">
    {chart_section("Budget vs Revenue", "budget_vs_revenue", "Each dot is one movie. Colour = audience rating. Higher budget generally correlates with higher revenue.")}
    {chart_section("Top 10 Highest Grossing Movies", "top_revenue_chart", "All-time box office leaders in the dataset.")}
  </div>

  <div class="section-title">🎬 People: Directors & Actors</div>
  <div class="charts-grid">
    {chart_section("Most Prolific Directors", "top_directors", "Directors with the most movie credits in the dataset.")}
    {chart_section("Most Appeared Actors", "top_actors", "Actors appearing most often in lead or top-3 cast roles.")}
  </div>

  <div class="section-title">🏆 Top Movies Tables</div>
  <div class="tables-grid">
    <div>
      <table>
        <thead><tr><th>Top Rated Movies</th><th>Rating</th><th>Votes</th></tr></thead>
        <tbody>{top_rated_rows}</tbody>
      </table>
    </div>
    <div>
      <table>
        <thead><tr><th>Highest Grossing Movies</th><th>Revenue</th></tr></thead>
        <tbody>{top_rev_rows}</tbody>
      </table>
    </div>
  </div>

</div>

<footer>
  Data source: TMDB 5000 Movie Dataset &nbsp;|&nbsp; Made with IBM Bob
</footer>

</body>
</html>
"""

with open('tmdb_analysis_report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('Report saved: tmdb_analysis_report.html')
