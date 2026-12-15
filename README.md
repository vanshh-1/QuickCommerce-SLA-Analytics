# Quick-Commerce Delivery SLA & Operations Bottleneck Analytics

**Author:** Vansh | [GitHub (@vanshh-1)](https://github.com/vanshh-1)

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

## How to Reproduce
1. **Install Dependencies & Run Python ETL:** Install packages via `pip install -r requirements.txt`, then run `python scripts/01_generate_raw_logs.py` and `python scripts/02_audit_and_clean.py` to generate the 43,882 audited records in `data/cleaned/cleaned_delivery_logs.csv`.
2. **Load MySQL Database:** Execute `sql/01_create_schema.sql` in MySQL Workbench or DBeaver, set your `MYSQL_PASSWORD` environment variable, run `python scripts/03_load_to_mysql.py`, and run `sql/02_sla_bottleneck_diagnostics.sql` and `sql/03_powerbi_views.sql`.
3. **Open Power BI Dashboard:** Open `powerbi/QuickCommerce_SLA_Control.pbix` in Power BI Desktop, go to **Transform data → Data source settings** to point the CSV source to your local `data/cleaned/cleaned_delivery_logs.csv` path, and click **Refresh**.

## Author
**Vansh** — [GitHub (@vanshh-1)](https://github.com/vanshh-1)
