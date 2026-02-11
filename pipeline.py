"""
BIGO LIVE Host Analytics - Data Pipeline
Processes raw streamer data, computes derived metrics, and generates
synthetic BIGO-specific columns (gifting revenue, host tiers, regions, etc.)
for the Host Analytics & Revenue Intelligence dashboard.
"""

import pandas as pd
import numpy as np

# Seed for reproducibility of all synthetic columns
np.random.seed(42)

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

# ============================================================
# SYNTHETIC BIGO-SPECIFIC COLUMNS
# ============================================================

# 1. Region — deterministic map from language
language_to_region = {
    'English': 'North America',
    'Korean': 'East Asia',
    'Chinese': 'East Asia',
    'Japanese': 'East Asia',
    'Russian': 'CIS',
    'Spanish': 'Latin America',
    'Portuguese': 'Latin America',
    'French': 'Europe',
    'German': 'Europe',
    'Italian': 'Europe',
    'Polish': 'Europe',
    'Czech': 'Europe',
    'Slovak': 'Europe',
    'Hungarian': 'Europe',
    'Swedish': 'Europe',
    'Finnish': 'Europe',
    'Greek': 'Europe',
    'Danish': 'Europe',
    'Turkish': 'Middle East',
    'Arabic': 'Middle East',
    'Thai': 'Southeast Asia',
    'Malay': 'Southeast Asia',
    'Vietnamese': 'Southeast Asia',
}
df['region'] = df['language'].map(language_to_region).fillna('Southeast Asia')

# 2. Content Category — weighted random by region
region_category_weights = {
    'Southeast Asia': {'Chat & Social': 0.30, 'Music': 0.25, 'Gaming': 0.15, 'Talent Show': 0.15, 'Dance': 0.10, 'Lifestyle': 0.05},
    'Latin America': {'Music': 0.25, 'Chat & Social': 0.25, 'Dance': 0.20, 'Gaming': 0.15, 'Talent Show': 0.10, 'Lifestyle': 0.05},
    'East Asia': {'Gaming': 0.30, 'Music': 0.20, 'Talent Show': 0.20, 'Chat & Social': 0.15, 'Dance': 0.10, 'Lifestyle': 0.05},
    'Middle East': {'Chat & Social': 0.30, 'Music': 0.25, 'Talent Show': 0.20, 'Gaming': 0.10, 'Lifestyle': 0.10, 'Dance': 0.05},
    'CIS': {'Gaming': 0.35, 'Chat & Social': 0.25, 'Music': 0.15, 'Talent Show': 0.10, 'Dance': 0.10, 'Lifestyle': 0.05},
    'Europe': {'Gaming': 0.30, 'Music': 0.20, 'Chat & Social': 0.20, 'Lifestyle': 0.15, 'Talent Show': 0.10, 'Dance': 0.05},
    'North America': {'Gaming': 0.35, 'Chat & Social': 0.20, 'Music': 0.15, 'Lifestyle': 0.15, 'Talent Show': 0.10, 'Dance': 0.05},
}

def assign_category(region):
    weights = region_category_weights.get(region, region_category_weights['Southeast Asia'])
    categories = list(weights.keys())
    probs = list(weights.values())
    return np.random.choice(categories, p=probs)

df['content_category'] = df['region'].apply(assign_category)

# 3. Agency Affiliated — probability based on performance tier
tier_agency_prob = {'S': 0.70, 'A': 0.70, 'B': 0.40, 'C': 0.20}
partnered_mask = df['partnered'].astype(str).str.lower() == 'true'
df['agency_affiliated'] = False

for idx in df.index:
    tier = df.loc[idx, 'performance_tier']
    is_partnered = partnered_mask[idx]
    prob = tier_agency_prob.get(tier, 0.20) if is_partnered else 0.05
    df.loc[idx, 'agency_affiliated'] = np.random.random() < prob

# 4. Agency Name — 5 fictional agencies or "Independent"
agencies = ['StarVision', 'LiveTalent', 'GlowStream', 'NextLevel', 'Pulse Media']
df['agency_name'] = df['agency_affiliated'].apply(
    lambda x: np.random.choice(agencies) if x else 'Independent'
)

# 5. Est. Gifting Revenue — based on viewership * engagement * stream time
category_multiplier = {
    'Chat & Social': 1.4,
    'Music': 1.2,
    'Talent Show': 1.3,
    'Dance': 1.1,
    'Gaming': 0.8,
    'Lifestyle': 0.9,
}

noise = np.random.uniform(0.7, 1.3, size=len(df))
df['est_gifting_revenue'] = (
    df['avg_viewers']
    * df['engagement_rate']
    * df['stream_time_hrs']
    * 0.05
    * df['content_category'].map(category_multiplier)
    * noise
).round(2)

# Clamp negative or zero values
df['est_gifting_revenue'] = df['est_gifting_revenue'].clip(lower=0.01)

# 6. Paying Viewer % — derived from engagement_rate, clamped 1-12%
base_paying = df['engagement_rate'] * 100 * 0.5  # rough transform
noise_paying = np.random.uniform(0.8, 1.2, size=len(df))
df['paying_viewer_pct'] = (base_paying * noise_paying).clip(1.0, 12.0).round(2)

# 7. Host Tier — based on composite_score + stream_time thresholds
def assign_host_tier(row):
    score = row['composite_score']
    hrs = row['stream_time_hrs']
    if score >= 0.80 and hrs >= 500:
        return 'Official S'
    elif score >= 0.65 and hrs >= 300:
        return 'Official A'
    elif score >= 0.45 and hrs >= 150:
        return 'Official B'
    elif score >= 0.30 or hrs >= 100:
        return 'Rising Star'
    else:
        return 'New Host'

df['host_tier'] = df.apply(assign_host_tier, axis=1)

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
total_gifting = df['est_gifting_revenue'].sum()
avg_paying = df['paying_viewer_pct'].mean()
agency_rate = df['agency_affiliated'].mean()
official_count = df[df['host_tier'].str.startswith('Official')].shape[0]
print(f"Total Watch Hours: {total_watch_hrs:,.0f}")
print(f"Median Engagement Rate: {median_engagement:.4f} ({median_engagement*100:.2f}%)")
print(f"Est. Total Gifting Revenue: ${total_gifting:,.2f}")
print(f"Avg Paying Viewer %: {avg_paying:.2f}%")
print(f"Agency Coverage: {agency_rate*100:.1f}%")
print(f"Official Hosts: {official_count}")
print()

print("--- Tier Distribution ---")
tier_counts = df['performance_tier'].value_counts().sort_index(ascending=False)
for tier, count in tier_counts.items():
    pct = count / len(df) * 100
    print(f"  {tier} Tier: {count} streamers ({pct:.1f}%)")
print()

print("--- Host Tier Distribution ---")
host_tier_counts = df['host_tier'].value_counts()
for tier, count in host_tier_counts.items():
    pct = count / len(df) * 100
    print(f"  {tier}: {count} hosts ({pct:.1f}%)")
print()

print("--- Region Distribution ---")
region_counts = df['region'].value_counts()
for region, count in region_counts.items():
    pct = count / len(df) * 100
    print(f"  {region}: {count} hosts ({pct:.1f}%)")
print()

print("--- Top 10 by Composite Score ---")
top10 = df.head(10)[['rank', 'channel', 'region', 'content_category', 'est_gifting_revenue', 'host_tier', 'performance_tier']]
print(top10.to_string(index=False))
print()

print("--- Sample of New Columns ---")
sample_cols = ['channel', 'region', 'content_category', 'agency_name',
               'est_gifting_revenue', 'paying_viewer_pct', 'host_tier']
print(df.head(5)[sample_cols].to_string(index=False))
