# BIGO LIVE Host Analytics & Revenue Intelligence Dashboard

Interactive dashboard analyzing 1,000 top live-streaming hosts to surface gifting revenue drivers, regional market trends, and talent pipeline opportunities for platform operations teams.

**[View Live Dashboard](https://jeanjyi.github.io/streaming-platform-analytics/dashboard.html)**

## Dashboard Sections

### Executive Overview
6 KPI cards (Est. Total Gifting Revenue, Median Engagement Rate, Avg Paying Viewer %, Agency Coverage, Total Watch Hours, Official Hosts) with engagement distribution, growth vs engagement scatter, gifting revenue by region, and revenue by content category.

### Content Ecosystem
Regional market share analysis (donut), regional performance matrix (bubble chart), agency vs independent comparison, and content category engagement vs revenue deep-dive.

### Revenue Intelligence
Agency performance comparison (grouped bar with dual axis), host tier distribution, paying viewer % by content category and host tier, and revenue vs paying viewer scatter.

### Host Rankings
Interactive sortable table with 6 filters (region, content category, host tier, language, performance tier, top N) and 11 columns including computed metrics, estimated revenue, and host tier badges.

### Methodology
Derived metric definitions, synthetic BIGO column documentation (with formulas and data disclosure), gifting revenue model, host tier classification, performance tier scoring, data quality notes, and platform operations application table.

## Computed Metrics

| Metric | Formula | Business Meaning |
|--------|---------|-----------------|
| Engagement Rate | Avg Viewers / Followers | Viewer stickiness |
| Follower Conversion Rate | Followers Gained / Views Gained | Growth efficiency |
| Watch Efficiency | Watch Time / Stream Time | Content density |
| Growth Velocity | Followers Gained / Followers | Audience growth rate |
| Peak-to-Average Ratio | Peak Viewers / Avg Viewers | Audience consistency |

## Synthetic BIGO Columns (7)

| Column | Derivation |
|--------|-----------|
| region | Language → 7 regional markets |
| content_category | Weighted random by region (6 categories) |
| agency_affiliated | Probability by performance tier |
| agency_name | 5 fictional agencies or Independent |
| est_gifting_revenue | Viewership × engagement × stream hours × category multiplier |
| paying_viewer_pct | Engagement-derived, clamped 1-12% |
| host_tier | Composite score + stream time thresholds (Official S/A/B, Rising Star, New Host) |

## Tech Stack
- **Data Pipeline:** Python (Pandas)
- **Frontend:** HTML, CSS, JavaScript
- **Visualization:** Plotly.js
- **Data Loading:** PapaParse

## Run Locally

```bash
# Clone the repo
git clone https://github.com/jeanjyi/streaming-platform-analytics.git
cd streaming-platform-analytics

# Start a local server
python3 -m http.server 8000

# Open http://localhost:8000/dashboard.html
```

## Data Pipeline

To regenerate the enriched dataset from the raw CSV:

```bash
python3 pipeline.py
```

This produces `twitchdata-enriched.csv` with 28 columns (11 original + 10 derived + 7 synthetic BIGO-specific).

## Built By
Jean Yi
