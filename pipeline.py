"""
Streaming Platform Analytics - Data Pipeline
Processes raw Twitch streamer data and computes derived metrics for dashboard.
"""

import pandas as pd
import numpy as np

# --- Load Raw Data ---
df = pd.read_csv('/Users/jeanyi/Documents/streaming/twitchdata-update.csv')

# --- Clean Column Names ---
df.columns = [
    'channel', 'watch_time_min', 'stream_time_min', 'peak_viewers',
    'avg_viewers', 'followers', 'followers_gained', 'views_gained',
    'partnered', 'mature', 'language'
]

# --- Compute Derived Metrics ---

# Watch time in hours (more readable)
df['watch_time_hrs'] = (df['watch_time_min'] / 60).round(0).astype(int)

# Stream time in hours
df['stream_time_hrs'] = (df['stream_time_min'] / 60).round(1)

# Engagement Rate: what % of followers actually tune in
df['engagement_rate'] = (df['avg_viewers'] / df['followers']).round(6)

# Follower Conversion Rate: how well views convert to follows
df['follower_conversion_rate'] = np.where(
    df['views_gained'] > 0,
    (df['followers_gained'] / df['views_gained']).round(6),
    0
)

# Watch Efficiency: avg concurrent viewers per minute streamed
df['watch_efficiency'] = np.where(
    df['stream_time_min'] > 0,
    (df['watch_time_min'] / df['stream_time_min']).round(1),
    0
)

# Growth Velocity: follower growth rate
df['growth_velocity'] = (df['followers_gained'] / df['followers']).round(6)

# Peak-to-Average Ratio: consistency (lower = more consistent)
df['peak_to_avg_ratio'] = np.where(
    df['avg_viewers'] > 0,
    (df['peak_viewers'] / df['avg_viewers']).round(2),
    0
)

# --- Performance Tier Scoring ---
# Normalize each metric to 0-1 using percentile rank
df['eng_pct'] = df['engagement_rate'].rank(pct=True)
df['growth_pct'] = df['growth_velocity'].rank(pct=True)
df['efficiency_pct'] = df['watch_efficiency'].rank(pct=True)

# Composite score: equal weight across the 3 metrics
df['composite_score'] = ((df['eng_pct'] + df['growth_pct'] + df['efficiency_pct']) / 3).round(4)

# Assign tiers based on composite score percentile
df['performance_tier'] = pd.cut(
    df['composite_score'].rank(pct=True),
    bins=[0, 0.30, 0.70, 0.90, 1.0],
    labels=['C', 'B', 'A', 'S'],
    include_lowest=True
)

# Rank by composite score (1 = best)
df['rank'] = df['composite_score'].rank(ascending=False, method='min').astype(int)

# --- Clean Up Temp Columns ---
df = df.drop(columns=['eng_pct', 'growth_pct', 'efficiency_pct'])

# --- Sort by rank ---
df = df.sort_values('rank').reset_index(drop=True)

# --- Export Enriched CSV ---
output_path = '/Users/jeanyi/Documents/streaming/twitchdata-enriched.csv'
df.to_csv(output_path, index=False)

# --- Summary Stats ---
print("=" * 60)
print("PIPELINE COMPLETE - Summary")
print("=" * 60)
print(f"Rows processed: {len(df)}")
print(f"Columns: {len(df.columns)}")
print(f"Output: {output_path}")
print()

print("--- KPI Values ---")
total_watch_hrs = df['watch_time_hrs'].sum()
median_engagement = df['engagement_rate'].median()
avg_growth = df['growth_velocity'].mean()
partner_rate = df['partnered'].mean()
print(f"Total Watch Hours: {total_watch_hrs:,.0f}")
print(f"Median Engagement Rate: {median_engagement:.4f} ({median_engagement*100:.2f}%)")
print(f"Average Growth Velocity: {avg_growth:.4f} ({avg_growth*100:.2f}%)")
print(f"Partner Rate: {partner_rate:.4f} ({partner_rate*100:.1f}%)")
print()

print("--- Tier Distribution ---")
tier_counts = df['performance_tier'].value_counts().sort_index(ascending=False)
for tier, count in tier_counts.items():
    pct = count / len(df) * 100
    print(f"  {tier} Tier: {count} streamers ({pct:.1f}%)")
print()

print("--- Top 10 by Composite Score ---")
top10 = df.head(10)[['rank', 'channel', 'language', 'engagement_rate', 'growth_velocity', 'watch_efficiency', 'performance_tier']]
print(top10.to_string(index=False))
print()

print("--- Sample of Enriched Columns ---")
sample_cols = ['channel', 'watch_time_hrs', 'engagement_rate', 'follower_conversion_rate',
               'watch_efficiency', 'growth_velocity', 'peak_to_avg_ratio', 'composite_score',
               'performance_tier', 'rank']
print(df.head(5)[sample_cols].to_string(index=False))
