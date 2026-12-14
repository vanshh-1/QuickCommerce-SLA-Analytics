CREATE DATABASE IF NOT EXISTS quickcommerce_ops;
USE quickcommerce_ops;

DROP TABLE IF EXISTS fact_deliveries;

CREATE TABLE fact_deliveries (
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