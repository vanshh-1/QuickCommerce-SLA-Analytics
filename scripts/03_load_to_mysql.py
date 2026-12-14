import os
﻿import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

DB_USER = "root"
DB_PASS = "YOUR_MYSQL_PASSWORD"
DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "quickcommerce_ops"

# 1. Ensure database exists
server_url = URL.create(
    drivername="mysql+mysqlconnector",
    username=DB_USER,
    password=DB_PASS,
    host=DB_HOST,
    port=DB_PORT,
)
server_engine = create_engine(server_url)
with server_engine.begin() as conn:
    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME};"))

# 2. Connect to quickcommerce_ops and ensure schema exists
db_url = URL.create(
    drivername="mysql+mysqlconnector",
    username=DB_USER,
    password=DB_PASS,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)
engine = create_engine(db_url)

create_table_sql = """
CREATE TABLE IF NOT EXISTS fact_deliveries (
    order_id VARCHAR(20) PRIMARY KEY,
    city VARCHAR(50) NOT NULL,
    zone VARCHAR(60) NOT NULL,
    order_timestamp DATETIME NOT NULL,
    picked_timestamp DATETIME NOT NULL,
    delivered_timestamp DATETIME NOT NULL,
    order_hour TINYINT NOT NULL,
    peak_window VARCHAR(30) NOT NULL,
    weather_condition VARCHAR(30) NOT NULL,
    traffic_density VARCHAR(20) NOT NULL,
    vehicle_type VARCHAR(30) NOT NULL,
    rider_rating DECIMAL(3,1) NOT NULL,
    restaurant_lat DECIMAL(9,6) NOT NULL,
    restaurant_lon DECIMAL(9,6) NOT NULL,
    delivery_lat DECIMAL(9,6) NOT NULL,
    delivery_lon DECIMAL(9,6) NOT NULL,
    distance_km DECIMAL(5,2) NOT NULL,
    prep_time_min DECIMAL(5,1) NOT NULL,
    transit_time_min DECIMAL(5,1) NOT NULL,
    total_delivery_min DECIMAL(5,1) NOT NULL,
    sla_target_min TINYINT NOT NULL DEFAULT 30,
    is_sla_breach TINYINT NOT NULL,
    INDEX idx_city_zone (city, zone),
    INDEX idx_peak_window (peak_window, order_hour),
    INDEX idx_conditions (traffic_density, weather_condition, vehicle_type)
);
"""

with engine.begin() as conn:
    conn.execute(text(create_table_sql))
    conn.execute(text("TRUNCATE TABLE fact_deliveries;"))

# 3. Load cleaned CSV
df = pd.read_csv("data/cleaned/cleaned_delivery_logs.csv")
df.to_sql(
    name="fact_deliveries",
    con=engine,
    if_exists="append",
    index=False,
    chunksize=5000,
)

with engine.connect() as conn:
    row_count = conn.execute(text("SELECT COUNT(*) FROM fact_deliveries;")).scalar()

print(f"Successfully loaded {row_count:,} rows into {DB_NAME}.fact_deliveries.")
