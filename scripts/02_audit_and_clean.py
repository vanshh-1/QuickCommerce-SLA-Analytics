import numpy as np
import pandas as pd

# 1. Load Raw Logs
df = pd.read_csv("data/raw/raw_delivery_logs.csv")
raw_count = len(df)

# Normalize string nulls
df.replace(["conditions NaN", "NaN", "nan", "null", ""], np.nan, inplace=True)

null_weather_before = df["weather_condition"].isna().sum()
null_traffic_before = df["traffic_density"].isna().sum()
null_time_before = df["time_picked"].isna().sum()

# 2. Drop rows missing essential timestamps
df.dropna(subset=["order_date", "time_ordered", "time_picked", "time_delivered"], inplace=True)

# 3. Standardize mixed date formats & handle midnight timestamp rollovers
df["clean_date"] = pd.to_datetime(df["order_date"], format="mixed", dayfirst=True)

dt_ordered = pd.to_datetime(df["clean_date"].dt.strftime("%Y-%m-%d") + " " + df["time_ordered"])
dt_picked = pd.to_datetime(df["clean_date"].dt.strftime("%Y-%m-%d") + " " + df["time_picked"])
dt_delivered = pd.to_datetime(df["clean_date"].dt.strftime("%Y-%m-%d") + " " + df["time_delivered"])

# If picked time is earlier than ordered time, it crossed midnight (+1 day)
dt_picked = dt_picked.where(dt_picked >= dt_ordered, dt_picked + pd.Timedelta(days=1))
dt_delivered = dt_delivered.where(dt_delivered >= dt_picked, dt_delivered + pd.Timedelta(days=1))

df["order_timestamp"] = dt_ordered
df["picked_timestamp"] = dt_picked
df["delivered_timestamp"] = dt_delivered
df["order_hour"] = df["order_timestamp"].dt.hour

# 4. Calculate exact Prep Time vs. Transit Time (in minutes)
df["prep_time_min"] = ((df["picked_timestamp"] - df["order_timestamp"]).dt.total_seconds() / 60).round(1)
df["transit_time_min"] = ((df["delivered_timestamp"] - df["picked_timestamp"]).dt.total_seconds() / 60).round(1)
df["total_delivery_min"] = (df["prep_time_min"] + df["transit_time_min"]).round(1)

# Filter impossible duration outliers
valid_time_mask = (
    df["prep_time_min"].between(1, 60) &
    df["transit_time_min"].between(1, 90)
)
df = df[valid_time_mask].copy()

# 5. Filter Impossible GPS Coordinates (India Bounding Box: Lat 8-37, Lon 68-97)
valid_gps_mask = (
    df["restaurant_lat"].between(8.0, 37.0) &
    df["delivery_lat"].between(8.0, 37.0) &
    df["restaurant_lon"].between(68.0, 97.0) &
    df["delivery_lon"].between(68.0, 97.0)
)
gps_dropped = (~valid_gps_mask).sum()
df = df[valid_gps_mask].copy()

# Vectorized Haversine Distance (km)
R = 6371.0
lat1, lon1 = np.radians(df["restaurant_lat"]), np.radians(df["restaurant_lon"])
lat2, lon2 = np.radians(df["delivery_lat"]), np.radians(df["delivery_lon"])
dlat, dlon = lat2 - lat1, lon2 - lon1
a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
df["distance_km"] = (2 * R * np.arcsin(np.sqrt(a))).round(2)

# Keep realistic quick-commerce delivery radius (up to 25 km)
df = df[df["distance_km"] <= 25.0].copy()

# 6. Impute Missing Weather & Traffic using City + Order Hour Mode
for col in ["weather_condition", "traffic_density"]:
    group_mode = df.groupby(["city", "order_hour"])[col].transform(
        lambda s: s.mode().iloc[0] if not s.mode().empty else np.nan
    )
    df[col] = df[col].fillna(group_mode).fillna(df[col].mode().iloc[0])

# 7. Engineer Operational Windows & 30-Min SLA Flag
def assign_window(h):
    if 12 <= h <= 14:
        return "Lunch Peak (12-3 PM)"
    elif 19 <= h <= 21:
        return "Dinner Peak (7-10 PM)"
    return "Off-Peak"

df["peak_window"] = df["order_hour"].apply(assign_window)
df["sla_target_min"] = 30
df["is_sla_breach"] = (df["total_delivery_min"] > 30).astype(int)

# Select clean schema columns for MySQL
final_cols = [
    "order_id", "city", "zone", "order_timestamp", "picked_timestamp", "delivered_timestamp",
    "order_hour", "peak_window", "weather_condition", "traffic_density", "vehicle_type",
    "rider_rating", "restaurant_lat", "restaurant_lon", "delivery_lat", "delivery_lon",
    "distance_km", "prep_time_min", "transit_time_min", "total_delivery_min",
    "sla_target_min", "is_sla_breach"
]
df_clean = df[final_cols]
df_clean.to_csv("data/cleaned/cleaned_delivery_logs.csv", index=False)

# Print Data Audit Report
print("=" * 52)
print("QUICK-COMMERCE DATA AUDITING SUMMARY")
print("=" * 52)
print(f"Raw Rows Loaded:               {raw_count:,}")
print(f"Missing Timestamps Dropped:    {null_time_before:,}")
print(f"Impossible GPS Rows Dropped:   {gps_dropped:,}")
print(f"Weather Nulls Imputed:         {null_weather_before:,}")
print(f"Traffic Nulls Imputed:         {null_traffic_before:,}")
print(f"Clean Rows Saved:              {len(df_clean):,}")
print(f"Overall 30-Min SLA Breach Rate:{df_clean['is_sla_breach'].mean()*100:.2f}%")
print(f"Avg Prep Time:                 {df_clean['prep_time_min'].mean():.1f} min")
print(f"Avg Transit Time:              {df_clean['transit_time_min'].mean():.1f} min")
print("=" * 52)