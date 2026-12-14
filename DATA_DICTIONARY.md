# Data Dictionary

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
