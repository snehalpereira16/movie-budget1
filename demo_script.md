# 🎬 TMDB 5000 — 5-Minute Class Demo Script

> **Total time: 5 minutes** · 1 min per section · Keep live Streamlit app open on screen

---

## ⏱ Minute 1 — The Question & The Data (0:00–1:00)

**Say:**
> "We looked at 4,803 movies from the TMDB dataset. The question we asked was:
> *What actually drives box-office revenue — budget, genre, or when you release?*
> And as a bonus: which genre gives you the best bang for your production dollar?"

**Show:** `app.py` → **Overview & KPIs page**

**Point to the 5 KPI tiles:**
- Median revenue: $56M — but mean is $117M
- "That gap tells you the whole story — a handful of blockbusters pull the average way up"
- "55% of films have *no* revenue data at all — only commercially active films report it"

**Transition:** "Before we could analyse anything, we had to clean the data."

---

## ⏱ Minute 2 — Cleaning Log (1:00–2:00)

**Show:** → **Cleaning Log page**

**Point to the table:**
- "1,037 films had budget = 0. That doesn't mean they were free — it means studios didn't report it."
- "1,427 films had revenue = 0 — same reason. We replaced all zeros with 'missing' so they don't bias our statistics."
- "8 films were still 'In Production' — we dropped those since they have no actual revenue."

**Point to the missing data bar chart:**
> "After cleaning, budget is missing for 57% of films and revenue for 55%.
> That's why all our revenue analyses use about 1,800 films, not 4,800."

**Key point:** "Being honest about missingness is as important as the analysis itself."

---

## ⏱ Minute 3 — 4 Charts (2:00–3:00)

**Show:** → **Charts page**

**Chart 1 — Budget vs Revenue scatter (30 sec):**
> "Every point is a film. The trend line has R² = 0.618 — budget alone explains 62% of revenue variance.
> Animation and Adventure cluster top-right. Drama and Horror cluster bottom-left."

**Chart 3 — ROI by genre (20 sec):**
> "Now flip the question. Per dollar spent, Horror wins — +466% median ROI.
> *Get Out* cost $5M and grossed $255M. *Paranormal Activity* cost $15,000 and grossed $193M."

**Chart 6 — Summer vs Non-Summer (10 sec):**
> "Summer releases earn 2.1 times more. That's statistically significant — p is 10 to the minus 13."

---

## ⏱ Minute 4 — 5 Insights (3:00–4:00)

**Show:** → **5 Insights page**

Quickly open each expander and read the number + so-what:

| # | Number | So what |
|---|---|---|
| 1 | r = 0.705, R² = 0.618 | Budget is the strongest lever — but 38% is still unexplained hit-or-miss |
| 2 | Animation CV = 82% | Most predictable genre — studios bank on sequels of proven IP |
| 3 | Horror ROI = +466% | Best capital efficiency — horror is the highest-EV bet per dollar |
| 4 | Summer 2.1× | Release timing is a strategy decision made months in advance |
| 5 | p = 0.131 for ratings | **Action and Drama are rated the same.** Revenue ≠ quality |

**Emphasise insight 5:**
> "This one surprised us. Despite earning 3–4× more revenue, Action films get essentially
> the same audience rating as Drama films. p = 0.131, effect size is negligible at 0.08.
> That means streaming platforms should not use box office as a proxy for quality."

---

## ⏱ Minute 5 — Notebook & Wrap-up (4:00–5:00)

**Show:** `tmdb_notebook.ipynb` briefly (or just mention it)

> "Every step in the analysis is documented in the Jupyter notebook with markdown explanations —
> why we made each choice, what the numbers mean, and what the limitations are."

**Show:** `README.md` or the GitHub repo

> "The app is deploy-ready on Streamlit Community Cloud — just push to GitHub,
> connect at share.streamlit.io, and it's live."

**Closing statement:**
> "Three takeaways:
> 1. **Budget drives revenue** — but not perfectly. The film industry has irreducible randomness.
> 2. **Horror is undervalued** — highest ROI by far, mostly ignored by major studios.
> 3. **Quality and revenue are independent** — audiences rate Drama the same as Action,
>    even though Action earns 4× more."

---

## 🗒 Q&A Cheat Sheet

| Question | Answer |
|---|---|
| Why log-log regression? | Both budget and revenue span 4 orders of magnitude. Log transform makes the relationship linear and stabilises variance. |
| Why not use all 4,803 films? | 55–57% are missing revenue/budget — including zeros would bias every statistic toward zero. |
| Why bootstrap for the median CI? | The standard SE formula assumes normality. With skewness = 4.9, it's not valid. Bootstrap makes no distributional assumptions. |
| What does p = 0.131 mean? | If H₀ were true (no difference), we'd see this gap 13% of the time by chance. Not unusual enough to be convincing. |
| How do you deploy on Streamlit? | Push repo to GitHub (include both CSVs), go to share.streamlit.io, connect repo, select app.py, click Deploy. Free hosting. |
| What's the R² of 0.618? | Budget explains 61.8% of variance in log-revenue. 38.2% is unexplained — the hit-or-miss factor of filmmaking. |

---

*Demo prepared with IBM Bob · TMDB 5000 Movie Dataset*
