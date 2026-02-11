# Streaming Platform Content & Engagement Intelligence Dashboard

Interactive dashboard analyzing 1,000 top live-streaming creators to surface KPIs, content ecosystem trends, and growth opportunities for platform operations teams.

**[View Live Dashboard](https://jeanjyi.github.io/streaming-platform-analytics/dashboard.html)**

## Dashboard Sections

### Executive Overview
4 KPI cards (Total Watch Hours, Median Engagement Rate, Avg Growth Velocity, Partner Rate) with engagement distribution, growth vs engagement scatter, language market breakdown, and content maturity comparison.

### Content Ecosystem
Language market share analysis, language performance matrix (bubble chart), partnered vs non-partnered comparison, and content maturity deep-dive.

### Streamer Rankings
Interactive sortable table with 5 filters (language, partner status, content type, performance tier, top N) and 11 columns including 5 computed metrics and performance tier badges.

### Methodology
Metric definitions, performance tier scoring methodology, data pipeline documentation, and data quality notes.

## Computed Metrics

| Metric | Formula | Business Meaning |
|--------|---------|-----------------|
| Engagement Rate | Avg Viewers / Followers | Viewer stickiness |
| Follower Conversion Rate | Followers Gained / Views Gained | Growth efficiency |
| Watch Efficiency | Watch Time / Stream Time | Content density |
| Growth Velocity | Followers Gained / Followers | Audience growth rate |
| Peak-to-Average Ratio | Peak Viewers / Avg Viewers | Audience consistency |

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

This produces `twitchdata-enriched.csv` with 21 columns (11 original + 10 computed).

## Built By
Jean Yi
