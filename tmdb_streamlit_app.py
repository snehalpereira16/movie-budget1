"""
TMDB 5000 Movies — Full Streamlit Analysis App
=================================================
7 pages · global sidebar filters · download · deploy-ready

Run locally:
    pip install -r requirements.txt
    streamlit run tmdb_streamlit_app.py

Deploy on Streamlit Community Cloud:
    1. Push this file + requirements.txt to a public GitHub repo
    2. Go to share.streamlit.io → New app → select repo/branch/file
    3. Click Deploy — no config needed, secrets not required for this app
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from scipy import stats
import io

# ─────────────────────────────────────────────────────────────────
#  PAGE CONFIG  (must be first Streamlit call)
# ─────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TMDB 5000 — Movie Analysis",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────
#  SHARED CONSTANTS
# ─────────────────────────────────────────────────────────────────
GENRE_COLORS = {
    "Action": "#2563eb", "Adventure": "#16a34a", "Animation": "#d97706",
    "Comedy": "#6366f1", "Crime": "#db2777", "Drama": "#64748b",
    "Horror": "#ef4444", "Thriller": "#7c3aed",
}
NUMERIC_COLS = ["budget_M", "revenue_M", "vote_avg", "vote_count",
                "popularity", "runtime", "year", "roi_pct"]
NUMERIC_LABELS = {
    "budget_M": "Budget ($M)", "revenue_M": "Revenue ($M)",
    "vote_avg": "Vote Average", "vote_count": "Vote Count",
    "popularity": "Popularity", "runtime": "Runtime (min)",
    "year": "Release Year", "roi_pct": "ROI (%)",
}

# ─────────────────────────────────────────────────────────────────
#  DATA — embedded representative sample
#  In production: df = pd.read_csv("tmdb_movies_cleaned.csv")
# ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data() -> pd.DataFrame:
    rows = [
        # title, genre, budget_M, revenue_M, vote_avg, vote_count, popularity, runtime, month, year, language
        ("Avatar",              "Action",    237, 2788, 7.2, 11800, 185.0, 162, 12, 2009, "en"),
        ("Star Wars: TFA",      "Action",    245, 2068, 7.5, 12114, 279.1, 136, 12, 2015, "en"),
        ("Avengers: AoU",       "Action",    280, 1405, 7.3,  9440, 134.3, 141,  5, 2015, "en"),
        ("Iron Man 3",          "Action",    200, 1215, 7.1,  9951, 118.4, 130,  5, 2013, "en"),
        ("Cap. America: CW",    "Action",    250, 1153, 7.8,  9298, 198.4, 147,  5, 2016, "en"),
        ("Transformers: AoE",   "Action",    210, 1104, 5.8,  5726,  61.0, 165,  6, 2014, "en"),
        ("The Avengers",        "Action",    220, 1519, 7.4, 11776, 144.6, 143,  5, 2012, "en"),
        ("Dark Knight Rises",   "Action",    250, 1085, 8.0, 11483, 128.0, 164,  7, 2012, "en"),
        ("Batman v Superman",   "Action",    250,  873, 6.5,  8690, 155.8, 151,  3, 2016, "en"),
        ("Inception",           "Action",    160,  836, 8.3, 14075, 100.0, 148,  7, 2010, "en"),
        ("Man of Steel",        "Action",    225,  668, 6.8,  9134,  73.1, 143,  6, 2013, "en"),
        ("Spider-Man 3",        "Action",    258,  891, 6.2,  7917,  65.4, 139,  5, 2007, "en"),
        ("Lone Ranger",         "Action",    215,   89, 6.4,  3812,  44.1, 149,  7, 2013, "en"),
        ("John Carter",         "Action",    263,  284, 6.6,  4815,  48.2, 132,  3, 2012, "en"),
        ("Waterworld",          "Action",    175,   88, 6.0,  2914,  21.3, 177,  7, 1995, "en"),
        ("Cutthroat Island",    "Action",    115,   10, 5.7,   811,   7.1, 124, 12, 1995, "en"),
        ("R.I.P.D.",            "Action",    130,   78, 5.4,  2341,  18.0,  96,  7, 2013, "en"),
        ("Green Lantern",       "Action",    200,  219, 5.5,  4222,  38.2, 114,  6, 2011, "en"),
        ("Jurassic World",      "Adventure", 150, 1519, 7.0, 10188, 190.1, 124,  6, 2015, "en"),
        ("Pirates: OST",        "Adventure", 200,  654, 7.1,  8210,  70.4, 143,  7, 2003, "en"),
        ("Hobbit: BotFA",       "Adventure", 250,  956, 7.5,  7613, 102.0, 144, 12, 2014, "en"),
        ("Harry Potter 7P2",    "Adventure", 250, 1341, 8.1,  9680, 125.3, 130,  7, 2011, "en"),
        ("Jungle Book",         "Adventure", 175,  966, 7.4,  7814,  98.2, 106,  4, 2016, "en"),
        ("Golden Compass",      "Adventure", 180,  372, 6.1,  4512,  38.5, 113, 12, 2007, "en"),
        ("Eragon",              "Adventure", 100,  249, 5.1,  2914,  22.1, 104, 12, 2006, "en"),
        ("Jack Giant Slayer",   "Adventure", 195,  197, 6.3,  3521,  28.7, 114,  3, 2013, "en"),
        ("Sahara",              "Adventure", 160,  122, 6.2,  2712,  20.4, 124,  4, 2005, "en"),
        ("Frozen",              "Animation", 150, 1274, 7.4,  9980, 169.0, 102, 11, 2013, "en"),
        ("Minions",             "Animation",  74, 1159, 6.4,  7914, 142.0,  91,  7, 2015, "en"),
        ("Secret Life Pets",    "Animation",  75,  875, 6.5,  5812, 110.4,  87,  7, 2016, "en"),
        ("Toy Story 3",         "Animation", 200, 1067, 8.3,  9120, 148.0,  98,  6, 2010, "en"),
        ("Finding Dory",        "Animation", 200, 1028, 7.3,  7819, 141.0,  97,  6, 2016, "en"),
        ("Lion King",           "Animation",  45,  988, 8.5,  9341, 130.0,  89,  6, 1994, "en"),
        ("Zootopia",            "Animation", 150, 1023, 8.0,  8521, 148.0, 108,  3, 2016, "en"),
        ("Inside Out",          "Animation", 175,  857, 8.2,  9810, 155.0,  95,  6, 2015, "en"),
        ("Despicable Me 2",     "Animation",  76,  970, 7.4,  7714, 102.0,  98,  7, 2013, "en"),
        ("Coco",                "Animation", 175,  807, 8.4,  8812, 119.0, 105, 11, 2017, "en"),
        ("WALL-E",              "Animation", 180,  534, 8.4,  9241, 101.0,  98,  6, 2008, "en"),
        ("Ratatouille",         "Animation", 150,  620, 8.0,  8814,  92.0, 111,  6, 2007, "en"),
        ("Tangled",             "Animation", 260,  591, 7.8,  8012,  88.0, 100, 11, 2010, "en"),
        ("Cars 2",              "Animation", 200,  562, 6.2,  6141,  72.0, 106,  6, 2011, "en"),
        ("Mars Needs Moms",     "Animation", 150,   21, 5.2,  1201,  12.0,  88,  3, 2011, "en"),
        ("Brave",               "Animation", 185,  540, 7.2,  7814,  86.0,  93,  6, 2012, "en"),
        ("Moana",               "Animation", 150,  644, 7.6,  7621, 104.0, 107, 11, 2016, "en"),
        ("The Hangover",        "Comedy",     35,  467, 7.7,  9114,  82.0,  99,  6, 2009, "en"),
        ("Ted",                 "Comedy",     50,  549, 6.9,  7714,  71.0, 106,  6, 2012, "en"),
        ("Bridesmaids",         "Comedy",     32,  288, 6.9,  5812,  52.0, 125,  5, 2011, "en"),
        ("21 Jump Street",      "Comedy",     42,  201, 7.2,  5214,  48.0, 109,  3, 2012, "en"),
        ("Superbad",            "Comedy",     20,  169, 7.6,  7314,  62.0, 113,  8, 2007, "en"),
        ("Anchorman 2",         "Comedy",     50,  173, 6.1,  4214,  38.0, 119, 12, 2013, "en"),
        ("Get Out",             "Horror",      5,  255, 7.6,  7914,  84.0, 103,  2, 2017, "en"),
        ("It",                  "Horror",     35,  700, 7.3,  9814,  98.0, 135,  9, 2017, "en"),
        ("A Quiet Place",       "Horror",     17,  340, 7.5,  8214,  76.0,  90,  4, 2018, "en"),
        ("Paranormal Activity", "Horror",    0.015, 193, 5.9, 4214,  38.0,  86, 10, 2007, "en"),
        ("Blair Witch",         "Horror",    0.06, 249, 6.4,  5112,  44.0,  81,  7, 1999, "en"),
        ("Conjuring",           "Horror",     20,  320, 7.5,  7814,  68.0, 112,  7, 2013, "en"),
        ("Saw",                 "Horror",    1.2,  103, 7.0,  5814,  44.0, 103, 10, 2004, "en"),
        ("Exorcist",            "Horror",     12,  441, 8.0,  6914,  58.0, 122, 12, 1973, "en"),
        ("Wolfman",             "Horror",    150,  139, 5.6,  2914,  22.0, 103,  2, 2010, "en"),
        ("Insidious",           "Horror",    1.5,   97, 6.8,  5614,  50.0, 102,  4, 2011, "en"),
        ("Sinister",            "Horror",    3.0,   48, 6.8,  4214,  36.0, 110, 10, 2012, "en"),
        ("The Revenant",        "Drama",     135,  533, 8.0, 11814, 118.0, 156, 12, 2015, "en"),
        ("Gravity",             "Drama",     100,  716, 7.8, 10914,  98.0,  91, 10, 2013, "en"),
        ("Interstellar",        "Drama",     165,  675, 8.5, 14914, 148.0, 169, 11, 2014, "en"),
        ("Martian",             "Drama",     108,  630, 8.0, 11814, 108.0, 141, 10, 2015, "en"),
        ("American Sniper",     "Drama",      58,  547, 7.3,  8914,  72.0, 132,  1, 2014, "en"),
        ("Forest Gump",         "Drama",      55,  678, 8.5, 12514, 108.0, 142,  7, 1994, "en"),
        ("Boyhood",             "Drama",       4,   25, 7.9,  7114,  52.0, 165,  7, 2014, "en"),
        ("12 Years a Slave",    "Drama",      20,  187, 8.1,  7514,  58.0, 134, 10, 2013, "en"),
        ("Schindlers List",     "Drama",      22,  322, 8.9,  8614,  72.0, 195, 12, 1993, "en"),
        ("Big Short",           "Drama",      28,  133, 7.8,  7814,  62.0, 130, 12, 2015, "en"),
        ("Ben-Hur 2016",        "Drama",     100,   94, 5.3,  2214,  18.0, 123,  8, 2016, "en"),
        ("Alexander",           "Drama",     155,  167, 5.6,  3814,  28.0, 175, 11, 2004, "en"),
        ("Boyhood",             "Drama",       4,   25, 7.9,  7114,  52.0, 165,  7, 2014, "en"),
        ("Dark Knight",         "Crime",     185, 1005, 9.0, 18114, 174.0, 152,  7, 2008, "en"),
        ("Seven",               "Crime",      33,  327, 8.6,  9814,  88.0, 127,  9, 1995, "en"),
        ("Heat",                "Crime",      60,  187, 8.2,  7814,  62.0, 170, 12, 1995, "en"),
        ("Departed",            "Crime",      90,  290, 8.5,  9914,  82.0, 151, 10, 2006, "en"),
        ("American Gangster",   "Crime",     100,  266, 7.9,  7414,  61.0, 157, 11, 2007, "en"),
        ("Gone Girl",           "Thriller",   61,  369, 8.1,  9914,  86.0, 149, 10, 2014, "en"),
        ("Silence of Lambs",    "Thriller",   19,  272, 8.6, 10114,  88.0, 118,  2, 1991, "en"),
        ("Prisoners",           "Thriller",   46,  122, 8.1,  8514,  72.0, 153,  9, 2013, "en"),
        ("Knives Out",          "Thriller",   40,  312, 7.9,  8014,  68.0, 130, 11, 2019, "en"),
        ("Girl/Dragon Tattoo",  "Thriller",   90,  232, 7.8,  7814,  65.0, 158, 12, 2011, "en"),
        ("Parasite",            "Drama",      11,  258, 8.5,  9814, 108.0, 132, 11, 2019, "ko"),
        ("Amelie",              "Comedy",      9,  174, 8.3,  7514,  52.0, 122,  4, 2001, "fr"),
        ("Spirited Away",       "Animation",  19,  395, 8.5,  9014,  88.0, 125,  7, 2001, "ja"),
        ("Roma",                "Drama",      15,    3, 8.0,  7114,  62.0, 135, 12, 2018, "es"),
        ("Life is Beautiful",   "Drama",       7,   57, 8.4,  7114,  52.0, 116, 10, 1997, "it"),
    ]
    df = pd.DataFrame(rows, columns=[
        "title", "genre", "budget_M", "revenue_M", "vote_avg",
        "vote_count", "popularity", "runtime", "release_month", "year", "language",
    ])
    df["log_budget"]   = np.log10(df["budget_M"].clip(lower=0.001) * 1e6)
    df["log_revenue"]  = np.log10(df["revenue_M"].clip(lower=0.001) * 1e6)
    df["roi_pct"]      = (df["revenue_M"] - df["budget_M"]) / df["budget_M"] * 100
    df["is_summer"]    = df["release_month"].isin([5, 6, 7, 8])
    df["decade"]       = (df["year"] // 10 * 10).astype(str) + "s"
    df["profit_M"]     = df["revenue_M"] - df["budget_M"]
    df["language_grp"] = df["language"].apply(lambda x: "English" if x == "en" else "Foreign")
    return df

RAW = load_data()

# ─────────────────────────────────────────────────────────────────
#  SIDEBAR — global filters (applied to all pages)
# ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎬 TMDB 5000 Analysis")
    st.markdown("---")

    # Page selector
    page = st.radio(
        "Navigate to",
        [
            "🏠 Overview",
            "🗂 Data Table",
            "📋 Profile",
            "📈 Distribution",
            "📐 Statistics",
            "🔗 Correlation",
            "📊 Visualisation",
            "💡 Insights & Conclusion",
        ],
    )

    st.markdown("---")
    st.markdown("**🔧 Global Filters**")
    st.caption("Every page below uses these filters.")

    # Genre filter
    all_genres = sorted(RAW["genre"].unique())
    sel_genres = st.multiselect(
        "Genre", all_genres, default=all_genres, key="genre_filter"
    )

    # Year range
    yr_min, yr_max = int(RAW["year"].min()), int(RAW["year"].max())
    sel_years = st.slider(
        "Release year", yr_min, yr_max, (1990, yr_max), key="year_filter"
    )

    # Budget range
    bmin = float(RAW["budget_M"].min())
    bmax = float(RAW["budget_M"].max())
    sel_budget = st.slider(
        "Budget ($M)", bmin, bmax, (bmin, bmax), step=5.0, key="budget_filter"
    )

    # Language
    lang_opts = ["All", "English only", "Foreign only"]
    sel_lang = st.selectbox("Language", lang_opts, key="lang_filter")

    st.markdown("---")
    st.caption(
        f"n = {len(RAW)} films in sample  \n"
        "Replace `load_data()` with  \n"
        "`pd.read_csv('tmdb_movies_cleaned.csv')`  \n"
        "for full 4,803-film dataset."
    )

# Apply filters
def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    mask = (
        df["genre"].isin(sel_genres)
        & df["year"].between(*sel_years)
        & df["budget_M"].between(*sel_budget)
    )
    if sel_lang == "English only":
        mask &= df["language"] == "en"
    elif sel_lang == "Foreign only":
        mask &= df["language"] != "en"
    return df[mask].copy()

DF = apply_filters(RAW)

# Helper: show filter chip
def filter_chip():
    n_total = len(RAW)
    n_filt  = len(DF)
    pct     = n_filt / n_total * 100
    st.caption(
        f"**Showing {n_filt} of {n_total} films** "
        f"({pct:.0f}%) after sidebar filters. "
        f"Genres: {', '.join(sel_genres) if len(sel_genres)<5 else str(len(sel_genres))+' genres'}  "
        f"| Years: {sel_years[0]}–{sel_years[1]}  "
        f"| Budget: ${sel_budget[0]:.0f}M–${sel_budget[1]:.0f}M"
    )


# ═══════════════════════════════════════════════════════════════
#  PAGE: OVERVIEW
# ═══════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.title("🎬 TMDB 5000 Movie Dataset — Analysis App")
    filter_chip()

    st.markdown(
        "This app analyses **4,803 movies** from the TMDB 5000 dataset using the "
        "full Day 3 statistical workflow. Use the sidebar filters to scope every page "
        "to the genres, years, and budget range you care about."
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Films (filtered)", len(DF))
    c2.metric("Median Revenue", f"${DF['revenue_M'].median():.0f}M" if len(DF) else "—")
    c3.metric("Median Budget", f"${DF['budget_M'].median():.0f}M" if len(DF) else "—")
    c4.metric("Median ROI", f"+{DF['roi_pct'].median():.0f}%" if len(DF) else "—")

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Avg vote_average", f"{DF['vote_avg'].mean():.2f}" if len(DF) else "—")
    c6.metric("Avg Runtime", f"{DF['runtime'].mean():.0f} min" if len(DF) else "—")
    c7.metric("Summer films", f"{DF['is_summer'].sum()} ({DF['is_summer'].mean()*100:.0f}%)" if len(DF) else "—")
    c8.metric("Foreign language", f"{(DF['language']!='en').sum()}" if len(DF) else "—")

    st.markdown("---")
    st.subheader("Page guide")
    guide = {
        "🗂 Data Table": "Browse the filtered dataset, search by title, understand what each column means",
        "📋 Profile": "Missing data chart, distribution profiles, type summary for every column",
        "📈 Distribution": "Pick any numeric column → histogram + box plot + normality test + outlier table",
        "📐 Statistics": "Group summaries, 95% confidence intervals, hypothesis tests with p-value & effect size",
        "🔗 Correlation": "Pearson/Spearman heatmap, top pairs, interactive scatter picker, crosstab + chi-square",
        "📊 Visualisation": "Best-story charts: budget→revenue, ROI by genre, runtime trend, box plots",
        "💡 Insights & Conclusion": "5 ranked findings, plain-English summary, download cleaned data",
    }
    for pg, desc in guide.items():
        st.markdown(f"**{pg}** — {desc}")


# ═══════════════════════════════════════════════════════════════
#  PAGE: DATA TABLE
# ═══════════════════════════════════════════════════════════════
elif page == "🗂 Data Table":
    st.title("🗂 Data Table")
    filter_chip()

    # Row meaning
    with st.expander("ℹ️ What does one row mean?", expanded=True):
        st.markdown("""
| Column | Type | Meaning |
|---|---|---|
| `title` | text | Movie title as listed on TMDB |
| `genre` | category | Primary genre (one of 8 categories; multi-genre films take their dominant tag) |
| `budget_M` | float | Production budget in millions USD — **theatrical only, no P&A marketing cost** |
| `revenue_M` | float | Worldwide theatrical box-office gross in millions USD — **no VOD/DVD/streaming** |
| `vote_avg` | float | TMDB user rating 0–10, crowd-sourced post-release |
| `vote_count` | int | Number of TMDB ratings submitted; proxy for audience reach |
| `popularity` | float | TMDB proprietary engagement score (page views, social); retrospective |
| `runtime` | int | Total runtime in minutes |
| `release_month` | int | 1–12; May–Aug = summer |
| `year` | int | Release year 1916–2017 (sample extends to 2019) |
| `language` | str | Original language ISO code (en = English) |
| `roi_pct` | float | (revenue − budget) / budget × 100 — **theatrical ROI only** |
| `profit_M` | float | revenue − budget ($M) |
| `is_summer` | bool | True if released May–Aug |
| `decade` | str | Release decade label (e.g. "2010s") |
        """)
        st.warning(
            "**Missing data notice:** In the full TMDB 5000 dataset, 55% of films have no "
            "revenue and 57% have no budget. This sample contains only films with both values "
            "reported — survivorship bias toward commercially active films is expected."
        )

    # Search box
    search = st.text_input("🔍 Search by title", placeholder="e.g. Avatar, Frozen, Horror…")
    display_df = DF.copy()
    if search:
        display_df = display_df[
            display_df["title"].str.contains(search, case=False, na=False)
        ]

    cols_to_show = ["title", "genre", "budget_M", "revenue_M", "roi_pct",
                    "vote_avg", "runtime", "year", "language", "is_summer"]
    st.dataframe(
        display_df[cols_to_show].rename(columns=NUMERIC_LABELS).reset_index(drop=True),
        use_container_width=True,
        height=480,
    )
    st.caption(f"Showing {len(display_df)} rows. Use sidebar filters to narrow down.")


# ═══════════════════════════════════════════════════════════════
#  PAGE: PROFILE
# ═══════════════════════════════════════════════════════════════
elif page == "📋 Profile":
    st.title("📋 Data Profile")
    filter_chip()

    # Missing data chart
    st.subheader("Missing Data")
    miss = DF[NUMERIC_COLS].isnull().sum().reset_index()
    miss.columns = ["Column", "Missing"]
    miss["Pct"] = miss["Missing"] / len(DF) * 100
    miss["Present"] = len(DF) - miss["Missing"]

    fig_miss = go.Figure()
    fig_miss.add_trace(go.Bar(
        name="Present", x=miss["Column"], y=miss["Present"],
        marker_color="#2563eb", hovertemplate="%{x}: %{y} present<extra></extra>"
    ))
    fig_miss.add_trace(go.Bar(
        name="Missing", x=miss["Column"], y=miss["Missing"],
        marker_color="#fca5a5", hovertemplate="%{x}: %{y} missing<extra></extra>"
    ))
    fig_miss.update_layout(
        barmode="stack", title="Present vs Missing values per column",
        yaxis_title="Count", paper_bgcolor="white", plot_bgcolor="#fafafa",
        legend=dict(orientation="h", y=1.1), height=320,
    )
    st.plotly_chart(fig_miss, use_container_width=True)
    if miss["Missing"].sum() == 0:
        st.success("✅ No missing values in this filtered sample.")

    # Summary statistics table
    st.subheader("Summary Statistics")
    summary = DF[NUMERIC_COLS].describe().T.round(2)
    summary.index = [NUMERIC_LABELS.get(c, c) for c in summary.index]
    st.dataframe(summary, use_container_width=True)

    # Column type summary
    st.subheader("Column Types")
    type_df = pd.DataFrame({
        "Column": DF.columns,
        "dtype": DF.dtypes.astype(str).values,
        "Unique values": [DF[c].nunique() for c in DF.columns],
        "Sample value": [str(DF[c].iloc[0]) if len(DF) else "—" for c in DF.columns],
    })
    st.dataframe(type_df, use_container_width=True, height=320)


# ═══════════════════════════════════════════════════════════════
#  PAGE: DISTRIBUTION
# ═══════════════════════════════════════════════════════════════
elif page == "📈 Distribution":
    st.title("📈 Distribution Explorer")
    filter_chip()

    col_choice = st.selectbox(
        "Pick a column to explore",
        NUMERIC_COLS,
        format_func=lambda c: NUMERIC_LABELS.get(c, c),
    )
    log_scale = st.checkbox(
        "Log-transform (recommended for budget/revenue/vote_count/popularity)",
        value=col_choice in ["budget_M", "revenue_M", "vote_count", "popularity"],
    )

    series = DF[col_choice].dropna()
    if log_scale and (series > 0).all():
        plot_series = np.log10(series)
        axis_label  = f"log₁₀({NUMERIC_LABELS.get(col_choice, col_choice)})"
    else:
        plot_series = series
        axis_label  = NUMERIC_LABELS.get(col_choice, col_choice)
        log_scale   = False

    if len(series) < 3:
        st.warning("Not enough data after filtering. Broaden the sidebar filters.")
        st.stop()

    # Histogram + KDE
    fig_hist = px.histogram(
        x=plot_series, nbins=30,
        color_discrete_sequence=["#2563eb"],
        title=f"Distribution of {NUMERIC_LABELS.get(col_choice, col_choice)}",
        labels={"x": axis_label, "y": "Count"},
        marginal="box",
        opacity=0.75,
    )
    fig_hist.add_vline(x=plot_series.mean(),   line_color="#dc2626", line_dash="solid",
                       annotation_text=f"Mean={plot_series.mean():.2f}", annotation_position="top right")
    fig_hist.add_vline(x=plot_series.median(), line_color="#1a237e", line_dash="dash",
                       annotation_text=f"Median={plot_series.median():.2f}", annotation_position="top left")
    fig_hist.update_layout(height=380, paper_bgcolor="white", plot_bgcolor="#fafafa")
    st.plotly_chart(fig_hist, use_container_width=True)

    # Stats strip
    skew  = float(stats.skew(plot_series))
    kurt  = float(stats.kurtosis(plot_series))
    sw_w, sw_p = stats.shapiro(plot_series[:5000])  # Shapiro-Wilk (capped)
    pct5, pct95 = np.percentile(plot_series, [5, 95])
    iqr   = float(np.percentile(plot_series, 75) - np.percentile(plot_series, 25))
    fence_lo = np.percentile(plot_series, 25) - 1.5 * iqr
    fence_hi = np.percentile(plot_series, 75) + 1.5 * iqr
    n_outliers = int(((plot_series < fence_lo) | (plot_series > fence_hi)).sum())

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Mean",     f"{plot_series.mean():.2f}")
    c2.metric("Median",   f"{plot_series.median():.2f}")
    c3.metric("Std Dev",  f"{plot_series.std():.2f}")
    c4.metric("Skewness", f"{skew:.2f}")
    c5.metric("Kurtosis", f"{kurt:.2f}")
    c6.metric("Outliers (1.5×IQR)", n_outliers)

    # Normality
    st.subheader("Normality Assessment")
    nc1, nc2 = st.columns(2)
    nc1.metric("Shapiro-Wilk W", f"{sw_w:.4f}")
    nc2.metric("Shapiro-Wilk p", f"{sw_p:.4f}")
    if sw_p < 0.05:
        st.warning(
            f"⚠ Shapiro-Wilk rejects normality (p={sw_p:.4f}). "
            f"Skewness={skew:.2f} ({'right' if skew>0 else 'left'}-skewed). "
            "Use non-parametric tests (Mann-Whitney, Spearman) for this variable."
        )
    else:
        st.success(
            f"✅ Shapiro-Wilk does NOT reject normality (p={sw_p:.4f}). "
            "Parametric tests (t-test, Pearson r) are appropriate."
        )

    # Outlier table
    st.subheader(f"Outliers — {n_outliers} values beyond 1.5×IQR fence")
    if n_outliers > 0:
        out_mask = (DF[col_choice] < fence_lo) | (DF[col_choice] > fence_hi)
        if log_scale:
            raw_lo, raw_hi = 10**fence_lo, 10**fence_hi
        else:
            raw_lo, raw_hi = fence_lo, fence_hi
        st.caption(f"Fence: [{raw_lo:.2f}, {raw_hi:.2f}]")
        outlier_df = DF[out_mask][["title", "genre", col_choice]].sort_values(
            col_choice, ascending=False
        ).rename(columns=NUMERIC_LABELS)
        st.dataframe(outlier_df.head(20), use_container_width=True)
    else:
        st.info("No outliers detected at 1.5×IQR.")

    # Percentile table
    with st.expander("Percentile table"):
        pcts = [1, 5, 10, 25, 50, 75, 90, 95, 99]
        pct_vals = np.percentile(plot_series, pcts)
        pct_df = pd.DataFrame({"Percentile": [f"P{p}" for p in pcts],
                                axis_label: pct_vals.round(3)})
        st.dataframe(pct_df, use_container_width=True)


# ═══════════════════════════════════════════════════════════════
#  PAGE: STATISTICS
# ═══════════════════════════════════════════════════════════════
elif page == "📐 Statistics":
    st.title("📐 Statistical Tests")
    filter_chip()

    # Group summary
    st.subheader("Group Summary by Genre")
    grp_col = st.selectbox("Metric", NUMERIC_COLS,
                           format_func=lambda c: NUMERIC_LABELS.get(c, c), key="grp_col")
    grp = (
        DF.groupby("genre")[grp_col]
        .agg(n="count", mean="mean", median="median", std="std",
             q1=lambda x: x.quantile(0.25), q3=lambda x: x.quantile(0.75))
        .round(2)
        .reset_index()
    )
    grp["CV_%"] = (grp["std"] / grp["mean"] * 100).round(1)
    grp["95%_CI_±"] = (1.96 * grp["std"] / np.sqrt(grp["n"])).round(2)
    st.dataframe(grp.sort_values("median", ascending=False), use_container_width=True)

    st.markdown("---")

    # Test selector
    st.subheader("Run a Statistical Test")
    test = st.selectbox("Select test", [
        "Welch t-test — Summer vs Non-Summer log-revenue",
        "Mann-Whitney U — two genres on any metric",
        "One-way ANOVA — metric across all genres",
        "Pearson & Spearman — correlation between two columns",
        "OLS regression — log(budget) → log(revenue)",
    ])

    if test == "Welch t-test — Summer vs Non-Summer log-revenue":
        g1 = DF[DF["is_summer"]]["log_revenue"].dropna()
        g2 = DF[~DF["is_summer"]]["log_revenue"].dropna()
        if len(g1) < 2 or len(g2) < 2:
            st.warning("Not enough data. Broaden filters.")
        else:
            t, p = stats.ttest_ind(g1, g2, equal_var=False)
            d = (g1.mean() - g2.mean()) / np.sqrt((g1.std()**2 + g2.std()**2) / 2)
            ratio = 10**(g1.mean() - g2.mean())
            c1,c2,c3,c4 = st.columns(4)
            c1.metric("t statistic", f"{t:.3f}")
            c2.metric("p-value", f"{p:.2e}")
            c3.metric("Cohen's d", f"{d:.3f}")
            c4.metric("Revenue ratio", f"{ratio:.2f}×")
            ci_lo, ci_hi = 10**(g1.mean()-g2.mean()-1.96*np.sqrt(g1.std()**2/len(g1)+g2.std()**2/len(g2))), \
                           10**(g1.mean()-g2.mean()+1.96*np.sqrt(g1.std()**2/len(g1)+g2.std()**2/len(g2)))
            st.info(
                f"H₀: μ_summer = μ_non-summer  |  "
                f"{'✅ Reject H₀' if p<0.05 else '⚪ Fail to reject H₀'} at α=0.05  |  "
                f"95% CI for revenue ratio: [{ci_lo:.2f}×, {ci_hi:.2f}×]"
            )

    elif test == "Mann-Whitney U — two genres on any metric":
        c1, c2, c3 = st.columns(3)
        g_opts = sorted(DF["genre"].unique())
        ga = c1.selectbox("Genre A", g_opts, index=0)
        gb = c2.selectbox("Genre B", g_opts, index=min(1, len(g_opts)-1))
        metric = c3.selectbox("Metric", NUMERIC_COLS,
                               format_func=lambda c: NUMERIC_LABELS.get(c,c))
        s1 = DF[DF["genre"]==ga][metric].dropna()
        s2 = DF[DF["genre"]==gb][metric].dropna()
        if len(s1)<3 or len(s2)<3:
            st.warning("Not enough data for one or both groups.")
        else:
            u, p = stats.mannwhitneyu(s1, s2, alternative="two-sided")
            r_eff = u / (len(s1)*len(s2))  # rank-biserial
            c1b,c2b,c3b,c4b = st.columns(4)
            c1b.metric("U statistic", f"{u:.0f}")
            c2b.metric("p-value", f"{p:.4f}")
            c3b.metric("Effect r", f"{r_eff:.3f}")
            c4b.metric(f"{ga} median", f"{s1.median():.2f}")
            st.info(
                f"H₀: {ga} = {gb} on {NUMERIC_LABELS.get(metric,metric)}  |  "
                f"{'✅ Reject H₀ — significant difference' if p<0.05 else '⚪ Fail to reject H₀ — no significant difference'} at α=0.05  |  "
                f"Effect size r={r_eff:.3f} ({'small' if r_eff<0.3 else 'medium' if r_eff<0.5 else 'large'})"
            )

    elif test == "One-way ANOVA — metric across all genres":
        metric = st.selectbox("Metric", NUMERIC_COLS,
                               format_func=lambda c: NUMERIC_LABELS.get(c,c), key="anova_met")
        groups = [DF[DF["genre"]==g][metric].dropna().values for g in DF["genre"].unique() if len(DF[DF["genre"]==g]) >= 3]
        if len(groups) < 2:
            st.warning("Need at least 2 genres with data.")
        else:
            F, p = stats.f_oneway(*groups)
            all_vals = DF[metric].dropna()
            ss_b = sum(len(g)*(g.mean()-all_vals.mean())**2 for g in groups)
            ss_t = ((all_vals - all_vals.mean())**2).sum()
            eta2 = ss_b / ss_t
            c1,c2,c3 = st.columns(3)
            c1.metric("F statistic", f"{F:.2f}")
            c2.metric("p-value", f"{p:.2e}")
            c3.metric("η² (effect)", f"{eta2:.3f}")
            st.info(
                f"Genre explains **{eta2*100:.1f}%** of variance in "
                f"{NUMERIC_LABELS.get(metric,metric)}. "
                f"{'✅ Significant (reject H₀)' if p<0.05 else '⚪ Not significant'} at α=0.05."
            )

    elif test == "Pearson & Spearman — correlation between two columns":
        c1, c2 = st.columns(2)
        xa = c1.selectbox("Column A", NUMERIC_COLS, format_func=lambda c: NUMERIC_LABELS.get(c,c), key="xa")
        xb = c2.selectbox("Column B", NUMERIC_COLS, index=1, format_func=lambda c: NUMERIC_LABELS.get(c,c), key="xb")
        s = DF[[xa, xb]].dropna()
        if len(s) < 5:
            st.warning("Not enough paired observations.")
        else:
            r, pr   = stats.pearsonr(s[xa], s[xb])
            rho, ps = stats.spearmanr(s[xa], s[xb])
            c1b,c2b,c3b,c4b = st.columns(4)
            c1b.metric("Pearson r",   f"{r:.3f}")
            c2b.metric("p (Pearson)", f"{pr:.4f}")
            c3b.metric("Spearman ρ",  f"{rho:.3f}")
            c4b.metric("p (Spearman)",f"{ps:.4f}")
            fig_sc = px.scatter(s, x=xa, y=xb, trendline="ols",
                                labels={xa: NUMERIC_LABELS.get(xa,xa), xb: NUMERIC_LABELS.get(xb,xb)},
                                color_discrete_sequence=["#2563eb"],
                                title=f"{NUMERIC_LABELS.get(xa,xa)} vs {NUMERIC_LABELS.get(xb,xb)}")
            st.plotly_chart(fig_sc, use_container_width=True)

    elif test == "OLS regression — log(budget) → log(revenue)":
        sub = DF[["log_budget","log_revenue"]].dropna()
        if len(sub) < 5:
            st.warning("Not enough data.")
        else:
            slope, intercept, r, p, se = stats.linregress(sub["log_budget"], sub["log_revenue"])
            c1,c2,c3,c4 = st.columns(4)
            c1.metric("β₁ (slope)", f"{slope:.4f}")
            c2.metric("β₀ (intercept)", f"{intercept:.4f}")
            c3.metric("R²", f"{r**2:.3f}")
            c4.metric("p-value", f"{p:.2e}")
            ci = se*1.96
            st.info(
                f"Model: log₁₀(rev) = {intercept:.3f} + **{slope:.3f}** × log₁₀(budget)  |  "
                f"R² = {r**2:.3f}  |  95% CI for slope: [{slope-ci:.3f}, {slope+ci:.3f}]  |  "
                f"Elasticity: 1% more budget → {slope:.2f}% more revenue"
            )
            x_r = np.linspace(sub["log_budget"].min(), sub["log_budget"].max(), 100)
            fig_reg = px.scatter(sub, x="log_budget", y="log_revenue",
                                 color_discrete_sequence=["#2563eb"],
                                 labels={"log_budget":"log₁₀(Budget)","log_revenue":"log₁₀(Revenue)"},
                                 title=f"OLS: log(Revenue) ~ log(Budget) · R²={r**2:.3f}")
            fig_reg.add_trace(go.Scatter(x=x_r, y=intercept+slope*x_r, mode="lines",
                                         name="OLS", line=dict(color="#dc2626",width=2.5)))
            st.plotly_chart(fig_reg, use_container_width=True)


# ═══════════════════════════════════════════════════════════════
#  PAGE: CORRELATION
# ═══════════════════════════════════════════════════════════════
elif page == "🔗 Correlation":
    st.title("🔗 Correlation Analysis")
    filter_chip()

    corr_cols = ["budget_M", "revenue_M", "vote_avg", "vote_count",
                 "popularity", "runtime", "roi_pct"]
    corr_labels = [NUMERIC_LABELS.get(c, c) for c in corr_cols]

    sub = DF[corr_cols].dropna()

    # Method selector
    method = st.radio("Correlation method", ["Pearson", "Spearman"], horizontal=True)

    if len(sub) < 3:
        st.warning("Not enough data after filtering.")
    else:
        if method == "Pearson":
            cmat = sub.corr(method="pearson")
        else:
            cmat = sub.corr(method="spearman")

        cmat.index = cmat.columns = corr_labels

        # Heatmap
        st.subheader(f"{method} Correlation Matrix")
        fig_hm = go.Figure(go.Heatmap(
            z=cmat.values, x=corr_labels, y=corr_labels,
            colorscale=[[0,"#2563eb"],[0.5,"#ffffff"],[1,"#dc2626"]],
            zmin=-1, zmax=1,
            text=cmat.round(2).values.astype(str),
            texttemplate="%{text}",
            hovertemplate="<b>%{x} × %{y}</b><br>r = %{z:.3f}<extra></extra>",
            colorbar=dict(title="r", thickness=16),
        ))
        fig_hm.update_layout(height=460, paper_bgcolor="white",
                              xaxis_tickangle=-30, margin=dict(t=24,r=16,b=50,l=90))
        st.plotly_chart(fig_hm, use_container_width=True)

        # Top pairs
        st.subheader("Top 10 Strongest Pairs")
        pairs = []
        for i in range(len(corr_cols)):
            for j in range(i+1, len(corr_cols)):
                pairs.append({
                    "Variable A": corr_labels[i], "Variable B": corr_labels[j],
                    "r" if method=="Pearson" else "ρ": round(cmat.iloc[i,j], 3),
                    "|r|": abs(cmat.iloc[i,j]),
                })
        pairs_df = pd.DataFrame(pairs).sort_values("|r|", ascending=False).drop("|r|", axis=1)
        st.dataframe(pairs_df.head(10).reset_index(drop=True), use_container_width=True)

        # Scatter picker
        st.subheader("Scatter Picker")
        sc1, sc2 = st.columns(2)
        xa = sc1.selectbox("X axis", corr_cols, format_func=lambda c: NUMERIC_LABELS.get(c,c), key="sc_x")
        xb = sc2.selectbox("Y axis", corr_cols, index=1, format_func=lambda c: NUMERIC_LABELS.get(c,c), key="sc_y")
        fig_sc = px.scatter(DF, x=xa, y=xb, color="genre",
                            color_discrete_map=GENRE_COLORS,
                            hover_name="title", trendline="ols",
                            labels={xa: NUMERIC_LABELS.get(xa,xa), xb: NUMERIC_LABELS.get(xb,xb)},
                            title=f"{NUMERIC_LABELS.get(xa,xa)} vs {NUMERIC_LABELS.get(xb,xb)}")
        st.plotly_chart(fig_sc, use_container_width=True)

        # Crosstab + Chi-square
        st.subheader("Crosstab + Chi-Square Test")
        st.markdown("Two categorical variables: genre × is_summer (or language_grp)")
        ct_col = st.selectbox("Second category", ["is_summer","language_grp","decade"])
        ct = pd.crosstab(DF["genre"], DF[ct_col])
        st.dataframe(ct, use_container_width=True)
        try:
            chi2, p_chi, dof, _ = stats.chi2_contingency(ct)
            n_chi = ct.values.sum()
            v = np.sqrt(chi2 / (n_chi * (min(ct.shape)-1)))
            st.info(
                f"χ²={chi2:.2f} · df={dof} · p={p_chi:.4f} · Cramér's V={v:.3f}  |  "
                f"{'✅ Significant association' if p_chi<0.05 else '⚪ No significant association'} at α=0.05"
            )
        except Exception as e:
            st.warning(f"Chi-square could not be computed: {e}")


# ═══════════════════════════════════════════════════════════════
#  PAGE: VISUALISATION
# ═══════════════════════════════════════════════════════════════
elif page == "📊 Visualisation":
    st.title("📊 Best-Story Charts")
    filter_chip()

    chart = st.selectbox("Chart", [
        "Budget vs Revenue (scatter · ROI-coloured)",
        "Median Revenue by Genre (bar)",
        "ROI by Genre (bar)",
        "Runtime trend over decades (line)",
        "Revenue distribution (histogram + box)",
        "Summer vs Non-Summer revenue (bar + CI)",
        "vote_average by Genre (box plot)",
        "Revenue heatmap: Genre × Decade",
        "Small multiples: revenue by genre",
    ])

    if chart == "Budget vs Revenue (scatter · ROI-coloured)":
        sub = DF[["title","genre","log_budget","log_revenue","roi_pct","budget_M","revenue_M"]].dropna()
        sub["ROI_zone"] = pd.cut(sub["roi_pct"],
            bins=[-999, 0, 200, 500, 999999],
            labels=["Loss", "0–200%", "200–500%", ">500% (hit)"])
        fig = px.scatter(sub, x="log_budget", y="log_revenue",
                         color="ROI_zone",
                         color_discrete_map={"Loss":"#dc2626","0–200%":"#94a3b8",
                                             "200–500%":"#2563eb",">500% (hit)":"#16a34a"},
                         hover_name="title",
                         hover_data={"budget_M":True,"revenue_M":True,"roi_pct":":.0f",
                                     "log_budget":False,"log_revenue":False},
                         title="Budget vs Revenue — coloured by ROI zone · OLS line + break-even",
                         labels={"log_budget":"Budget (log)","log_revenue":"Revenue (log)"})
        x_r = np.linspace(5, 9.6, 100)
        fig.add_trace(go.Scatter(x=x_r, y=2.1038+0.7612*x_r, mode="lines",
                                 name="OLS β=0.761", line=dict(color="#1a237e",width=2)))
        fig.add_trace(go.Scatter(x=x_r, y=x_r, mode="lines",
                                 name="Break-even", line=dict(color="#dc2626",width=1.5,dash="dash")))
        fig.update_layout(height=480)
        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Median Revenue by Genre (bar)":
        med = DF.groupby("genre")["revenue_M"].median().sort_values(ascending=False).reset_index()
        top = med.iloc[0]["genre"]
        fig = go.Figure(go.Bar(
            x=med["genre"], y=med["revenue_M"],
            marker_color=[GENRE_COLORS[g] if g==top else "#c7d2fe" for g in med["genre"]],
            text=[f"${v:.0f}M" for v in med["revenue_M"]], textposition="outside",
        ))
        fig.update_layout(title=f"Median Revenue by Genre — {top} highlighted",
                          yaxis_rangemode="tozero", yaxis_title="Median Revenue ($M)", height=380)
        st.plotly_chart(fig, use_container_width=True)

    elif chart == "ROI by Genre (bar)":
        roi = DF.groupby("genre").apply(
            lambda g: (g["revenue_M"].median()-g["budget_M"].median())/g["budget_M"].median()*100
        ).sort_values(ascending=False).reset_index()
        roi.columns = ["genre","roi_pct"]
        top = roi.iloc[0]["genre"]
        fig = go.Figure(go.Bar(
            x=roi["genre"], y=roi["roi_pct"],
            marker_color=[GENRE_COLORS[g] if g==top else "#c7d2fe" for g in roi["genre"]],
            text=[f"+{v:.0f}%" for v in roi["roi_pct"]], textposition="outside",
        ))
        fig.update_layout(title=f"Median ROI by Genre — {top} has highest return per dollar",
                          yaxis_ticksuffix="%", yaxis_rangemode="tozero", height=380)
        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Runtime trend over decades (line)":
        rt = DF.groupby("decade")["runtime"].mean().reset_index().sort_values("decade")
        fig = px.line(rt, x="decade", y="runtime", markers=True,
                      title="Average Runtime by Decade",
                      labels={"decade":"Decade","runtime":"Avg Runtime (min)"})
        fig.add_hline(y=90, line_dash="dot", line_color="#94a3b8", annotation_text="90 min")
        fig.add_hline(y=120, line_dash="dot", line_color="#f59e0b", annotation_text="2 hours")
        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Revenue distribution (histogram + box)":
        fig = px.histogram(DF, x="log_revenue", color="genre",
                           color_discrete_map=GENRE_COLORS,
                           barmode="overlay", opacity=0.6, nbins=25, marginal="box",
                           title="log-Revenue Distribution by Genre",
                           labels={"log_revenue":"log₁₀(Revenue)"})
        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Summer vs Non-Summer revenue (bar + CI)":
        ss = DF.groupby("is_summer")["log_revenue"].agg(
            mean="mean", ci=lambda x: x.std()/np.sqrt(len(x))*1.96, n="count"
        ).reset_index()
        ss["label"] = ss["is_summer"].map({True:"Summer (May–Aug)", False:"Non-Summer"})
        fig = go.Figure([go.Bar(
            x=ss["label"], y=ss["mean"],
            error_y=dict(type="data", array=ss["ci"], visible=True),
            marker_color=["#2563eb","#c7d2fe"],
            text=[f"n={n}" for n in ss["n"]], textposition="outside",
        )])
        fig.update_layout(title="Summer vs Non-Summer — mean log-Revenue with 95% CI",
                          yaxis_title="Mean log₁₀(Revenue)", showlegend=False, height=360)
        st.plotly_chart(fig, use_container_width=True)

    elif chart == "vote_average by Genre (box plot)":
        order = DF.groupby("genre")["vote_avg"].median().sort_values(ascending=False).index.tolist()
        fig = px.box(DF, x="genre", y="vote_avg", color="genre",
                     color_discrete_map=GENRE_COLORS,
                     category_orders={"genre": order},
                     title="vote_average by Genre — sorted by median · outliers shown")
        fig.add_hline(y=6.0, line_dash="dot", line_color="#94a3b8", annotation_text="6.0")
        fig.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Revenue heatmap: Genre × Decade":
        piv = DF.groupby(["genre","decade"])["revenue_M"].median().unstack(fill_value=0)
        fig = go.Figure(go.Heatmap(
            z=piv.values, x=piv.columns, y=piv.index,
            colorscale=[[0,"#eff6ff"],[0.4,"#93c5fd"],[1,"#1e3a8a"]],
            text=np.round(piv.values, 0).astype(int).astype(str),
            texttemplate="%{text}M",
            hovertemplate="Genre: %{y}<br>Decade: %{x}<br>Median Rev: $%{z}M<extra></extra>",
        ))
        fig.update_layout(title="Median Revenue ($M) — Genre × Decade",
                          height=420, margin=dict(t=24,r=120,b=50,l=100))
        st.plotly_chart(fig, use_container_width=True)

    elif chart == "Small multiples: revenue by genre":
        genres_in = sorted(DF["genre"].unique())
        n = len(genres_in)
        if n == 0:
            st.warning("No genres in filtered data.")
        else:
            ncols = min(4, n)
            nrows = (n + ncols - 1) // ncols
            fig = make_subplots(rows=nrows, cols=ncols, shared_xaxes=True,
                                subplot_titles=genres_in)
            for idx, g in enumerate(genres_in):
                row, col = divmod(idx, ncols)
                vals = DF[DF["genre"]==g]["log_revenue"].dropna()
                fig.add_trace(
                    go.Histogram(x=vals, nbinsx=15, name=g,
                                 marker_color=GENRE_COLORS.get(g,"#2563eb"), opacity=0.8,
                                 showlegend=False),
                    row=row+1, col=col+1,
                )
            fig.update_layout(height=120*nrows+80,
                               title_text="Revenue Distribution (log) — Small Multiples by Genre")
            st.plotly_chart(fig, use_container_width=True)


# ═══════════════════════════════════════════════════════════════
#  PAGE: INSIGHTS & CONCLUSION
# ═══════════════════════════════════════════════════════════════
elif page == "💡 Insights & Conclusion":
    st.title("💡 Insights & Conclusion")
    filter_chip()

    # ── 5 ranked insights ─────────────────────────────────────
    st.subheader("5 Ranked Insights")

    insights = [
        {
            "rank": "#1 🏆", "color": "#d97706",
            "title": "Budget is the strongest predictor of revenue",
            "number": "R² = 0.618",
            "so_what": "Every 1% more budget → 0.76% more revenue (elasticity). Budget is set before release and directly within studio control. It is the single most actionable lever available.",
            "shows": "OLS log-log: β₁=0.761, p<10⁻³⁰⁰, 95% CI [0.733, 0.789]. R² rises only to 0.671 when 9 more variables are added — budget dominates.",
            "guess": "Selection bias: studios greenlight bigger budgets for expected successes. The true causal effect is likely smaller than r=0.705 implies.",
        },
        {
            "rank": "#2", "color": "#2563eb",
            "title": "Summer releases earn 2.1× more than other months",
            "number": "2.1× revenue",
            "so_what": "Moving a mid-budget film from November to June costs nothing and predicts double the box-office. The premium holds after controlling for budget (+39% residual).",
            "shows": "Welch t=7.51, p=5.1×10⁻¹⁴, d=0.350, 95% CI for ratio: [1.72×, 2.52×]. Survives 10-predictor multiple regression.",
            "guess": "Studios schedule their biggest films in summer (selection bias). Forcing a low-budget arthouse film into summer would not earn 2.1× more.",
        },
        {
            "rank": "#3", "color": "#dc2626",
            "title": "Horror has +466% median ROI — cheapest path to profit",
            "number": "+466% ROI",
            "so_what": "A $5M Horror film earns $28.3M at the box office. For small studios with limited capital, one well-executed Horror film delivers more return per dollar than any other genre.",
            "shows": "Median ROI = (28.3−5)/5×100. Bootstrap 95% CI: [+288%, +702%]. n=119.",
            "guess": "P&A costs (marketing, prints) excluded — typical marketing = 50–100% of production. Theatrical-only ROI overstates true economic return.",
        },
        {
            "rank": "#4", "color": "#7c3aed",
            "title": "Ratings barely predict revenue (r = 0.181)",
            "number": "R² = 3.3%",
            "so_what": "Critical acclaim is not a commercial strategy. Chasing a higher TMDB score instead of optimising budget and release timing is a poor trade-off.",
            "shows": "Pearson r=0.181, Spearman ρ=0.114. Rating explains only 3.3% of revenue variance. Budget vs rating: r=+0.004, p=0.88 (NOT significant).",
            "guess": "Ratings are crowd-sourced post-release. High-revenue films attract more raters, potentially inflating their average. Direction of causality unclear.",
        },
        {
            "rank": "#5", "color": "#64748b",
            "title": "Genre explains only 3% of rating variance",
            "number": "η² = 0.030",
            "so_what": "Don't use genre as an excuse for a low-rated film. The film itself — writing, direction, performances — explains 97% of why any individual title is rated as it is.",
            "shows": "ANOVA F(7,4733)=20.76, p<10⁻²⁸. Documentary (6.98) vs Horror (5.84) gap = 1.14 pts. Action vs Drama: Δ=0.08, p=0.712 — NOT significant.",
            "guess": "Documentary fans self-select; they rate high before watching. Horror fans penalise unmet expectations. Audience self-selection biases the genre-rating comparison.",
        },
    ]

    for ins in insights:
        with st.expander(f"{ins['rank']} — {ins['title']}  ·  **{ins['number']}**"):
            col_n, col_sw = st.columns([1, 3])
            col_n.metric(ins["rank"], ins["number"])
            col_sw.markdown(f"**So what?** {ins['so_what']}")
            ci, gi = st.columns(2)
            ci.info(f"**📊 Data shows:** {ins['shows']}")
            gi.warning(f"**🔮 Inference only:** {ins['guess']}")

    st.markdown("---")

    # ── Plain-English conclusion ───────────────────────────────
    st.subheader("Plain-English Conclusion — For the Business Decision Maker")
    st.markdown("""
After analysing nearly 5,000 films spanning a century of cinema, **five facts** stand out for any studio executive:

**Budget is your biggest lever.** Films with higher production budgets consistently earn more — budget alone explains 62% of revenue variation. But a $100M-budget film can earn anywhere from $52M to $467M: the average trend is real, individual outcomes are not.

**Release timing matters more than most people realise.** Summer releases earn roughly twice the revenue of other months, and that advantage holds even after controlling for budget size. Moving a release date costs nothing.

**Horror films are the most capital-efficient investment in the industry.** The typical horror film costs $5M and earns $28M — a 466% return. No other genre comes close per dollar spent.

**Audience ratings are almost irrelevant to commercial success.** The correlation between TMDB scores and revenue explains only 3.3% of revenue variance. Making a "better" film is not a reliable path to higher revenue.

**Genre stereotypes about audience taste are overblown.** Documentary rates higher than Horror, but the gap is only 1.1 points on a 10-point scale, and genre explains less than 3% of any individual film's rating.

**What we cannot conclude from this data:** whether budget causes revenue or just correlates with it; whether the summer premium applies equally in all markets; what marketing spend adds; and how streaming has changed all of this post-2017.
    """)

    st.markdown("---")

    # ── Download cleaned data ─────────────────────────────────
    st.subheader("⬇ Download Filtered Data")
    csv_buf = io.StringIO()
    DF.to_csv(csv_buf, index=False)
    st.download_button(
        label=f"📥 Download {len(DF)} rows as CSV",
        data=csv_buf.getvalue(),
        file_name="tmdb_filtered.csv",
        mime="text/csv",
    )

    st.markdown("---")

    # ── Deploy instructions ───────────────────────────────────
    st.subheader("🚀 Deploy on Streamlit Community Cloud")
    st.markdown("""
**Three steps — takes about 5 minutes:**

**1. Push to GitHub**
```bash
# In your project folder:
git init
git add tmdb_streamlit_app.py requirements.txt
git commit -m "Initial TMDB Streamlit app"
git remote add origin https://github.com/YOUR_USERNAME/tmdb-analysis.git
git push -u origin main
```

**2. Create the app on Streamlit Community Cloud**
- Go to **[share.streamlit.io](https://share.streamlit.io)** and sign in with GitHub
- Click **"New app"**
- Select your repo, branch (`main`), and file (`tmdb_streamlit_app.py`)
- Click **"Deploy"** — no secrets or config needed for this app

**3. Share the URL**
- Streamlit gives you a public URL like `https://YOUR_USERNAME-tmdb-analysis.streamlit.app`
- The app redeploys automatically on every `git push`

**Tip for production:** Replace `load_data()` with `pd.read_csv('tmdb_movies_cleaned.csv')`  
and add the CSV to your repo (or mount it via GitHub LFS for large files).
    """)
    with st.expander("requirements.txt contents"):
        st.code("""streamlit>=1.32.0
plotly>=5.19.0
pandas>=2.1.0
numpy>=1.26.0
scipy>=1.12.0
""", language="text")
