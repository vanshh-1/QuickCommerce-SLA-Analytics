import numpy as np
import pandas as pd
from datetime import datetime, timedelta

rng = np.random.default_rng(42)
N = 45000

# City and Zone lookup with base coordinates
city_zones = {
    "Bengaluru": [("Koramangala", 12.9352, 77.6245), ("Indiranagar", 12.9784, 77.6408), ("Whitefield", 12.9698, 77.7500)],
    "Mumbai": [("Andheri West", 19.1363, 72.8277), ("Bandra", 19.0596, 72.8295), ("Powai", 19.1176, 72.9060)],
    "Delhi NCR": [("Gurugram DLF", 28.4595, 77.0266), ("Connaught Place", 28.6304, 77.2177), ("Noida Sec-18", 28.5708, 77.3261)],
    "Hyderabad": [("Gachibowli", 17.4401, 78.3489), ("Hitech City", 17.4435, 78.3772), ("Banjara Hills", 17.4126, 78.4392)],
    "Pune": [("Koregaon Park", 18.5362, 73.8940), ("Hinjewadi", 18.5913, 73.7389), ("Viman Nagar", 18.5679, 73.9143)]
}

cities = list(city_zones.keys())
city_probs = [0.28, 0.24, 0.22, 0.14, 0.12]
chosen_cities = rng.choice(cities, size=N, p=city_probs)

zones, rest_lats, rest_lons, deliv_lats, deliv_lons = [], [], [], [], []
for c in chosen_cities:
    z_name, lat, lon = city_zones[c][rng.integers(0, 3)]
    zones.append(z_name)
    r_lat = lat + rng.normal(0, 0.012)
    r_lon = lon + rng.normal(0, 0.012)
    # Delivery offset (~1 to 7 km)
    d_lat = r_lat + rng.normal(0, 0.025)
    d_lon = r_lon + rng.normal(0, 0.025)
    rest_lats.append(round(r_lat, 6))
    rest_lons.append(round(r_lon, 6))
    deliv_lats.append(round(d_lat, 6))
    deliv_lons.append(round(d_lon, 6))

# Order timestamps weighted toward Lunch (12-15) and Dinner (19-23)
hour_weights = np.array([
    0.01, 0.005, 0.002, 0.002, 0.003, 0.005,
    0.01, 0.02, 0.03, 0.035, 0.04, 0.06,
    0.09, 0.10, 0.07, 0.04, 0.035, 0.04,
    0.06, 0.10, 0.11, 0.08, 0.035, 0.018
])
hour_weights /= hour_weights.sum()

base_date = datetime(2026, 9, 1)
days_offset = rng.integers(0, 60, size=N)
order_hours = rng.choice(np.arange(24), size=N, p=hour_weights)
order_mins = rng.integers(0, 60, size=N)

weather_opts = ["Sunny", "Cloudy", "Rainy", "Stormy", "Fog"]
weather = rng.choice(weather_opts, size=N, p=[0.42, 0.28, 0.18, 0.06, 0.06])

traffic = []
for h in order_hours:
    if h in [12, 13, 14, 19, 20, 21]:
        traffic.append(rng.choice(["Medium", "High", "Jam"], p=[0.20, 0.45, 0.35]))
    elif h in [9, 10, 11, 17, 18, 22]:
        traffic.append(rng.choice(["Low", "Medium", "High"], p=[0.25, 0.50, 0.25]))
    else:
        traffic.append(rng.choice(["Low", "Medium"], p=[0.75, 0.25]))
traffic = np.array(traffic)

vehicles = rng.choice(["Motorcycle", "Scooter", "Electric_Scooter", "Bicycle"], size=N, p=[0.48, 0.30, 0.17, 0.05])
rider_ratings = np.round(np.clip(rng.normal(4.6, 0.35, size=N), 2.5, 5.0), 1)

# Realistic Prep Time (min) & Transit Time (min) with embedded operational bottlenecks
prep_mins, transit_mins = [], []
for i in range(N):
    h = order_hours[i]
    # Bottleneck 1: Kitchen prep surges during Dinner Peak (19-21) and Lunch Peak (12-14)
    base_prep = rng.normal(9.5, 2.5)
    if h in [19, 20, 21]:
        base_prep += rng.normal(5.5, 2.0)
    elif h in [12, 13, 14]:
        base_prep += rng.normal(3.5, 1.5)
    prep = max(3, int(round(base_prep)))

    # Bottleneck 2: Traffic Jam + Rainy/Stormy weather + Bicycle/Electric Scooter battery drag
    dist_approx = np.hypot(deliv_lats[i] - rest_lats[i], deliv_lons[i] - rest_lons[i]) * 111
    speed_factor = {"Motorcycle": 1.0, "Scooter": 1.08, "Electric_Scooter": 1.18, "Bicycle": 1.55}[vehicles[i]]
    traffic_add = {"Low": 0, "Medium": 3, "High": 7, "Jam": 12}[traffic[i]]
    weather_add = {"Sunny": 0, "Cloudy": 1, "Fog": 3, "Rainy": 5, "Stormy": 8}[weather[i]]

    transit = max(4, int(round((dist_approx * 2.4 * speed_factor) + traffic_add + weather_add + rng.normal(0, 1.8))))
    prep_mins.append(prep)
    transit_mins.append(transit)

# Construct formatted timestamps with deliberate dirty anomalies
order_dates_str, time_ordered_str, time_picked_str, time_delivered_str = [], [], [], []
for i in range(N):
    dt_ord = base_date + timedelta(days=int(days_offset[i]), hours=int(order_hours[i]), minutes=int(order_mins[i]))
    dt_pick = dt_ord + timedelta(minutes=prep_mins[i])
    dt_deliv = dt_pick + timedelta(minutes=transit_mins[i])

    # Dirty Anomaly A: Mixed date formats
    if rng.random() < 0.35:
        order_dates_str.append(dt_ord.strftime("%Y/%m/%d"))
    else:
        order_dates_str.append(dt_ord.strftime("%d-%m-%Y"))

    time_ordered_str.append(dt_ord.strftime("%H:%M"))
    time_picked_str.append(dt_pick.strftime("%H:%M"))
    time_delivered_str.append(dt_deliv.strftime("%H:%M"))

df = pd.DataFrame({
    "order_id": [f"QC_{100000 + i}" for i in range(N)],
    "city": chosen_cities,
    "zone": zones,
    "order_date": order_dates_str,
    "time_ordered": time_ordered_str,
    "time_picked": time_picked_str,
    "time_delivered": time_delivered_str,
    "weather_condition": weather,
    "traffic_density": traffic,
    "vehicle_type": vehicles,
    "rider_rating": rider_ratings,
    "restaurant_lat": rest_lats,
    "restaurant_lon": rest_lons,
    "delivery_lat": deliv_lats,
    "delivery_lon": deliv_lons
})

# Dirty Anomaly B: Missing / corrupted weather & traffic strings (~4% each)
df.loc[rng.choice(N, int(N * 0.04), replace=False), "weather_condition"] = "conditions NaN"
df.loc[rng.choice(N, int(N * 0.02), replace=False), "weather_condition"] = np.nan
df.loc[rng.choice(N, int(N * 0.045), replace=False), "traffic_density"] = np.nan

# Dirty Anomaly C: Impossible GPS coordinates (~1.5% zeroed or inverted)
bad_gps_idx = rng.choice(N, int(N * 0.015), replace=False)
df.loc[bad_gps_idx[:len(bad_gps_idx)//2], ["restaurant_lat", "restaurant_lon"]] = 0.0
df.loc[bad_gps_idx[len(bad_gps_idx)//2:], "delivery_lat"] *= -1

# Dirty Anomaly D: Missing picked timestamps (~1%)
df.loc[rng.choice(N, int(N * 0.01), replace=False), "time_picked"] = np.nan

df.to_csv("data/raw/raw_delivery_logs.csv", index=False)
print(f"Generated data/raw/raw_delivery_logs.csv with {len(df):,} rows.")