from pathlib import Path
import re

root = Path(".")

# 1. Write .gitignore
gitignore_text = """# Python cache & virtual environments
__pycache__/
*.py[cod]
*$py.class
venv/
.venv/
env/

# Secrets & environment variables
.env
*.secret

# Power BI & OS temporary files
~$*.pbix
*.tmp
.DS_Store
Thumbs.db
"""
(root / ".gitignore").write_text(gitignore_text, encoding="utf-8")

# 2. Write README.md
readme_text = """# Quick-Commerce Delivery SLA & Operations Bottleneck Analytics

End-to-end operational analytics pipeline auditing **45,000** quick-commerce delivery logs across five Indian metro cities (**Bengaluru, Mumbai, Delhi NCR, Hyderabad, Pune**) to isolate 30-minute SLA breach drivers and simulate kitchen preparation improvements.

## Business Problem
Quick-commerce operations teams lose margin and customer retention when orders breach the 30-minute delivery SLA. Rather than treating late deliveries as a single fleet issue, this project separates **kitchen preparation time** from **rider transit time** across city zones, peak meal windows, traffic congestion, weather, and vehicle classes.

## Tech Stack
* **Python (`pandas`, `numpy`, `sqlalchemy`):** Automated data auditing, mixed date/midnight rollover standardization, India GPS bounding-box validation, Haversine distance calculation, grouped mode imputation, and MySQL ETL ingestion.
* **MySQL 8.0 & DBeaver:** Relational schema design (`fact_deliveries`), composite indexing, CTE & window-function bottleneck attribution, and analytical views (`vw_city_zone_summary`, `vw_hourly_heatmap`).
* **Power BI Desktop (DAX):** Two-page Operations Control Tower with conditional peak-hour heatmaps, city-level drill-throughs, and a dynamic **What-If Prep Delay Reduction** simulation parameter.

## Data Auditing & Pipeline Summary
* **Raw Operational Logs:** `45,000` records (`data/raw/raw_delivery_logs.csv`)
* **Records Removed:** `450` missing timestamps + `668` invalid/zeroed GPS coordinates
* **Missing Values Imputed:** `2,667` weather records + `2,025` traffic records (imputed via City + Order Hour mode)
* **Clean Production Dataset:** `43,882` validated orders (`60.94%` baseline 30-minute SLA compliance; `11.98 min` avg prep time vs. `16.30 min` avg transit time)

## Key Operational Findings & What-If Impact
1. **Peak Meal Window Overload:** Kitchen prep delays surge during **Dinner Peak (7–10 PM)** (`15.0 min` avg prep) and **Lunch Peak (12–3 PM)** (`13.0 min` avg prep), compounding road congestion to push hourly breach rates above **65%** between 19:00 and 21:00.
2. **Traffic & Weather Compounding:** Across hyperlocal zones (e.g., Bengaluru's Indiranagar, Koramangala, and Whitefield), `Jam` traffic conditions drive SLA breach rates to **83.83%**, compared to **5.65%** under `Low` traffic.
3. **Last-Mile Fleet Mismatch:** Bicycles suffer a **56.62%** SLA breach rate (`7.34 min/km`) compared to **36.08%** for motorcycles (`5.90 min/km`), signaling a dispatch rule gap on routes exceeding `3.5 km`.
4. **What-If Simulation (5-Min Prep Reduction):** Reducing kitchen prep time by **5 minutes** (subject to a 3-minute kitchen floor) lifts overall SLA compliance from **60.94%** to **79.04%** (**+18.10 percentage points**), rescuing **7,942** late orders without adding fleet headcount.

## Dashboard Preview
### 1. Operations Control Tower & What-If Prep Simulator
![Operations Control Tower](assets/control_tower_dashboard.png)

### 2. City-Level Zone Deep-Dive (Drill-Through)
![Zone Deep-Dive](assets/zone_deep_dive.png)

## Documentation
* **[Data Dictionary](DATA_DICTIONARY.md):** Schema definitions, data types, domain values, SQL views, and DAX measure specifications.
* **[Methodology](METHODOLOGY.md):** End-to-end data generation, cleaning rules, SQL diagnostic attribution logic, and What-If simulation math.

## Repository Structure

    QuickCommerce_SLA_Analytics/
    ├── assets/                   # Power BI dashboard screenshots
    ├── data/
    │   ├── raw/                  # Raw messy operational logs (45,000 rows)
    │   └── cleaned/              # Audited dataset (43,882 rows)
    ├── powerbi/
    │   └── QuickCommerce_SLA_Control.pbix
    ├── scripts/
    │   ├── 01_generate_raw_logs.py
    │   ├── 02_audit_and_clean.py
    │   ├── 03_load_to_mysql.py
    │   └── 04_generate_docs.py
    ├── sql/
    │   ├── 01_create_schema.sql
    │   ├── 02_sla_bottleneck_diagnostics.sql
    │   └── 03_powerbi_views.sql
    ├── .gitignore
    ├── DATA_DICTIONARY.md
    ├── METHODOLOGY.md
    └── README.md
"""
(root / "README.md").write_text(readme_text, encoding="utf-8")

# 3. Write DATA_DICTIONARY.md
dict_text = """# Data Dictionary

## 1. Production Fact Table (`cleaned_delivery_logs.csv` / `quickcommerce_ops.fact_deliveries`)
Contains **43,882** audited quick-commerce delivery records across 5 Indian metro cities.

| Column Name | Data Type | Unit / Format | Description & Valid Values |
|---|---|---|---|
| `order_id` | `VARCHAR(20)` | String (PK) | Unique order identifier (`QC_100000` to `QC_144999`). |
| `city` | `VARCHAR(50)` | Category | Metro market (`Bengaluru`, `Mumbai`, `Delhi NCR`, `Hyderabad`, `Pune`). |
| `zone` | `VARCHAR(60)` | Category | Hyperlocal dark-store/restaurant hub (15 zones total, 3 per city). |
| `order_timestamp` | `DATETIME` | `YYYY-MM-DD HH:MM:SS` | Standardized timestamp when the customer placed the order. |
| `picked_timestamp` | `DATETIME` | `YYYY-MM-DD HH:MM:SS` | Timestamp when the rider picked up the order (midnight-rollover adjusted). |
| `delivered_timestamp` | `DATETIME` | `YYYY-MM-DD HH:MM:SS` | Timestamp when the order was handed to the customer. |
| `order_hour` | `TINYINT` | `0–23` | Hour of day extracted from `order_timestamp`. |
| `peak_window` | `VARCHAR(30)` | Category | Demand window: `Lunch Peak (12-3 PM)` (12–14), `Dinner Peak (7-10 PM)` (19–21), or `Off-Peak`. |
| `weather_condition` | `VARCHAR(30)` | Category | Ambient weather (`Sunny`, `Cloudy`, `Rainy`, `Stormy`, `Fog`); nulls imputed via City + Hour mode. |
| `traffic_density` | `VARCHAR(20)` | Category | Road congestion tier (`Low`, `Medium`, `High`, `Jam`); nulls imputed via City + Hour mode. |
| `vehicle_type` | `VARCHAR(30)` | Category | Assigned delivery fleet (`Motorcycle`, `Scooter`, `Electric_Scooter`, `Bicycle`). |
| `rider_rating` | `DECIMAL(3,1)` | `2.5–5.0` | Customer rating of the assigned delivery partner. |
| `restaurant_lat` | `DECIMAL(9,6)` | Degrees (`°N`) | Pickup latitude validated within India's bounding box (`8.0°` to `37.0°`). |
| `restaurant_lon` | `DECIMAL(9,6)` | Degrees (`°E`) | Pickup longitude validated within India's bounding box (`68.0°` to `97.0°`). |
| `delivery_lat` | `DECIMAL(9,6)` | Degrees (`°N`) | Drop-off latitude validated within India's bounding box (`8.0°` to `37.0°`). |
| `delivery_lon` | `DECIMAL(9,6)` | Degrees (`°E`) | Drop-off longitude validated within India's bounding box (`68.0°` to `97.0°`). |
| `distance_km` | `DECIMAL(5,2)` | Kilometers (`<= 25.0`) | Great-circle Haversine distance between pickup and drop-off coordinates. |
| `prep_time_min` | `DECIMAL(5,1)` | Minutes (`1.0–60.0`) | Kitchen/dark-store preparation duration (`picked_timestamp - order_timestamp`). |
| `transit_time_min` | `DECIMAL(5,1)` | Minutes (`1.0–90.0`) | Rider transit duration (`delivered_timestamp - picked_timestamp`). |
| `total_delivery_min` | `DECIMAL(5,1)` | Minutes | Total order fulfillment time (`prep_time_min + transit_time_min`). |
| `sla_target_min` | `TINYINT` | Minutes (`30`) | Contractual delivery SLA benchmark (`30` minutes). |
| `is_sla_breach` | `TINYINT` | Binary (`0` or `1`) | `1` if `total_delivery_min > 30` (late delivery); `0` if delivered within 30 minutes. |

---

## 2. Analytical MySQL Views (`sql/03_powerbi_views.sql`)

### `vw_city_zone_summary`
Aggregates order volume, SLA compliance percentage, and average prep/transit/total times grouped by `city` and `zone`.

### `vw_hourly_heatmap`
Aggregates hourly order volume, breached order counts, SLA breach percentage, and average prep/transit times grouped by `city`, `order_hour`, and `peak_window`.

---

## 3. Power BI DAX Measures (`_Measures`)

| Measure Name | Formula Logic | Purpose |
|---|---|---|
| `Total Orders` | `COUNTROWS(fact_deliveries)` | Total audited order count (`43,882`). |
| `Breached Orders` | `SUM(fact_deliveries[is_sla_breach])` | Count of deliveries exceeding 30 minutes (`17,140`). |
| `On-Time Orders` | `[Total Orders] - [Breached Orders]` | Count of deliveries completed within 30 minutes (`26,742`). |
| `SLA Compliance %` | `DIVIDE([On-Time Orders], [Total Orders], 0)` | Baseline on-time delivery rate (`60.94%`). |
| `SLA Breach Rate %` | `DIVIDE([Breached Orders], [Total Orders], 0)` | Baseline late delivery rate (`39.06%`). |
| `Simulated On-Time Orders` | Row-by-row `SUMX` recalculating `MAX(3, prep_time_min - Reduction) + transit_time_min <= 30` | Evaluates order-level SLA compliance under What-If prep reductions. |
| `Projected SLA Compliance %` | `DIVIDE([Simulated On-Time Orders], [Total Orders], 0)` | Simulated SLA compliance rate (`79.04%` at a 5-min reduction). |
| `SLA Compliance Gain (pp)` | `([Projected SLA Compliance %] - [SLA Compliance %]) * 100` | Percentage-point improvement over baseline (`+18.10 pp` at 5 min). |
| `Additional On-Time Orders` | `[Simulated On-Time Orders] - [On-Time Orders]` | Net late orders rescued (`7,942` at 5 min). |
"""
(root / "DATA_DICTIONARY.md").write_text(dict_text, encoding="utf-8")

# 4. Write METHODOLOGY.md
method_text = """# Methodology & Analytical Architecture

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
"""
(root / "METHODOLOGY.md").write_text(method_text, encoding="utf-8")

# 5. Create assets directory if missing
(root / "assets").mkdir(exist_ok=True)

# 6. Scrub hardcoded password from scripts/03_load_to_mysql.py
loader_path = root / "scripts" / "03_load_to_mysql.py"
if loader_path.exists():
    code = loader_path.read_text(encoding="utf-8")
    if "REDACTED_SECRET" in code:
        if "import os" not in code:
            code = "import os\n" + code
        code = code.replace('password="REDACTED_SECRET"', 'password=os.getenv("MYSQL_PASSWORD", "YOUR_MYSQL_PASSWORD")')
        loader_path.write_text(code, encoding="utf-8")

# 7. Print Final Audit Report
print("=" * 62)
print("FINAL REPOSITORY FILE & SECURITY AUDIT")
print("=" * 62)
for p in sorted(root.rglob("*")):
    if p.is_file() and "__pycache__" not in p.parts and ".git" not in p.parts:
        rel = p.relative_to(root).as_posix()
        size_mb = p.stat().st_size / (1024 * 1024)
        print(f"{rel:<44} {size_mb:6.2f} MB")

leaks = []
for p in sorted(root.rglob("*")):
    if p.is_file() and p.suffix in {".py", ".sql", ".md", ".txt"}:
        if "REDACTED_SECRET" in p.read_text(encoding="utf-8", errors="ignore"):
            leaks.append(p.relative_to(root).as_posix())

print("-" * 62)
if leaks:
    print(f"SECURITY ALERT: Password found in {leaks}")
else:
    print("SECURITY CHECK PASSED: 0 hardcoded passwords found.")

for img in ["assets/control_tower_dashboard.png", "assets/zone_deep_dive.png"]:
    if not (root / img).exists():
        print(f"ACTION NEEDED: Save Power BI screenshot to {img}")
print("=" * 62)