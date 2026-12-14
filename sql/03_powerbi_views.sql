USE quickcommerce_ops;

CREATE OR REPLACE VIEW vw_city_zone_summary AS
SELECT
    city,
    zone,
    COUNT(*) AS total_orders,
    SUM(is_sla_breach) AS breached_orders,
    ROUND(100.0 * (1 - AVG(is_sla_breach)), 2) AS sla_compliance_pct,
    ROUND(AVG(prep_time_min), 1) AS avg_prep_min,
    ROUND(AVG(transit_time_min), 1) AS avg_transit_min,
    ROUND(AVG(total_delivery_min), 1) AS avg_total_min
FROM fact_deliveries
GROUP BY city, zone;

CREATE OR REPLACE VIEW vw_hourly_heatmap AS
SELECT
    city,
    order_hour,
    peak_window,
    COUNT(*) AS total_orders,
    SUM(is_sla_breach) AS breached_orders,
    ROUND(100.0 * AVG(is_sla_breach), 2) AS sla_breach_pct,
    ROUND(AVG(prep_time_min), 1) AS avg_prep_min,
    ROUND(AVG(transit_time_min), 1) AS avg_transit_min
FROM fact_deliveries
GROUP BY city, order_hour, peak_window;