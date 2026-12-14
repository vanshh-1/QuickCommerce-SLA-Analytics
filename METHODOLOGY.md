# Methodology & Analytical Architecture

## 1. Pipeline Overview
This project replicates a production quick-commerce operations analytics workflow across four stages:

    Raw Logs (45,000) --> Python Auditing & Feature Engineering --> MySQL 8.0 Diagnostics --> Power BI Control Tower

## 2. Stage 1: Data Generation & Auditing (`scripts/01_generate_raw_logs.py`, `scripts/02_audit_and_clean.py`)
To evaluate operational bottlenecks under realistic failure modes, `01_generate_raw_logs.py` generates **45,000** orders across 5 Indian metro markets with embedded data quality anomalies and operational stress patterns. `02_audit_and_clean.py` enforces the following deterministic audit rules:

1. **Null & Corrupt Token Standardization:** Replaces placeholder strings (`"conditions NaN"`, `"NaN"`, `"null"`, `""`) with true `NaN` values and drops records missing core lifecycle timestamps (`450` rows removed).
2. **Mixed Date Parsing & Midnight Rollover Correction:** Parses mixed `%Y/%m/%d` and `%d-%m-%Y` formats via `pd.to_datetime(..., format="mixed", dayfirst=True)`. When `picked_timestamp < order_timestamp` or `delivered_timestamp < picked_timestamp` (orders placed near `23:55` and delivered after `00:00`), `+1 day` is added to preserve true elapsed minutes.
3. **Duration & Geospatial Bounding-Box Validation:**
   * Filters extreme timestamp anomalies outside `1–60 min` for prep time and `1–90 min` for transit time.
   * Drops `668` records with zeroed (`0.0, 0.0`) or sign-inverted coordinates outside India's geographic bounding box (`8.0°N–37.0°N`, `68.0°E–97.0°E`).
   * Computes vectorized great-circle **Haversine distance** (`distance_km`) and caps hyperlocal delivery radius at `25.0 km`.
4. **Contextual Mode Imputation:** Imputes `2,667` missing `weather_condition` entries and `2,025` missing `traffic_density` entries using the statistical mode grouped by `(city, order_hour)` so city-level weather and rush-hour patterns remain intact.

## 3. Stage 2: MySQL Schema & Bottleneck Attribution (`sql/01_create_schema.sql` – `03_powerbi_views.sql`)
Audited logs (`43,882` rows) are loaded into `quickcommerce_ops.fact_deliveries` via SQLAlchemy (`scripts/03_load_to_mysql.py`) with composite indexes on `(city, zone)`, `(peak_window, order_hour)`, and `(traffic_density, weather_condition, vehicle_type)`.

Diagnostic queries (`sql/02_sla_bottleneck_diagnostics.sql`) isolate SLA breach drivers across:
* **Zone Scorecards:** Identifying high-breach micro-markets within each city.
* **Meal Window Segmentation:** Comparing Lunch Peak (`12–14`), Dinner Peak (`19–21`), and Off-Peak prep-to-transit ratios.
* **Weather × Traffic Interaction:** Measuring compounding transit delays during `High`/`Jam` congestion and `Rainy`/`Stormy` weather.
* **Fleet Speed Audit:** Calculating `min_per_km` across `Bicycle`, `Electric_Scooter`, `Scooter`, and `Motorcycle` fleets.
* **Mutually Exclusive Bottleneck Ranking:** Using a Common Table Expression (CTE) and `DENSE_RANK()` window function to classify every breached order (`is_sla_breach = 1`) into its primary root cause.

## 4. Stage 3: Power BI Control Tower & What-If Simulation (`powerbi/QuickCommerce_SLA_Control.pbix`)
* **Operations Control Tower (Page 1):** Tracks overall KPIs (`60.94%` SLA compliance, `11.98 min` avg prep, `16.30 min` avg transit), a conditional 24-hour City × Hour breach heatmap, fleet and meal-window bottleneck charts, and a city summary table.
* **Zone Deep-Dive (Page 2):** Configured with a `city` drill-through filter and a dynamic DAX title measure (`SELECTEDVALUE`), exposing zone-level breach rankings, a Zone × Traffic Density heatmap, and a distance-vs-transit scatter plot by vehicle class.
* **What-If Prep Delay Reduction Simulation:** Uses a numeric range parameter (`0` to `10` minutes, default `5`) evaluated order-by-order via `SUMX`:
  `Simulated Total Time = MAX(3, prep_time_min - Reduction) + transit_time_min`
  Enforcing a **3-minute minimum preparation floor** prevents unrealistic zero-minute kitchen prep assumptions while quantifying exact SLA gains (`+18.10 pp` compliance lift and `7,942` rescued orders at a 5-minute reduction).
