USE quickcommerce_ops;

-- ============================================================================
-- QUERY 1: City & Zone SLA Compliance Scorecard
-- ============================================================================
SELECT
    city,
    zone,
    COUNT(*) AS total_orders,
    SUM(is_sla_breach) AS breached_orders,
    ROUND(100.0 * (1 - AVG(is_sla_breach)), 2) AS sla_compliance_pct,
    ROUND(100.0 * AVG(is_sla_breach), 2) AS sla_breach_pct,
    ROUND(AVG(prep_time_min), 1) AS avg_prep_min,
    ROUND(AVG(transit_time_min), 1) AS avg_transit_min,
    ROUND(AVG(total_delivery_min), 1) AS avg_total_min
FROM fact_deliveries
GROUP BY city, zone
ORDER BY sla_breach_pct DESC;


-- ============================================================================
-- QUERY 2: Peak Lunch & Dinner Window Segmentation
-- ============================================================================
SELECT
    peak_window,
    COUNT(*) AS total_orders,
    SUM(is_sla_breach) AS breached_orders,
    ROUND(100.0 * AVG(is_sla_breach), 2) AS sla_breach_pct,
    ROUND(AVG(prep_time_min), 1) AS avg_prep_min,
    ROUND(AVG(transit_time_min), 1) AS avg_transit_min,
    ROUND(100.0 * AVG(prep_time_min / total_delivery_min), 1) AS prep_share_of_time_pct
FROM fact_deliveries
GROUP BY peak_window
ORDER BY sla_breach_pct DESC;


-- ============================================================================
-- QUERY 3: Traffic Density & Weather Condition Compounding Impact
-- ============================================================================
SELECT
    traffic_density,
    weather_condition,
    COUNT(*) AS total_orders,
    ROUND(100.0 * AVG(is_sla_breach), 2) AS sla_breach_pct,
    ROUND(AVG(transit_time_min), 1) AS avg_transit_min,
    ROUND(AVG(total_delivery_min), 1) AS avg_total_min
FROM fact_deliveries
GROUP BY traffic_density, weather_condition
HAVING COUNT(*) >= 100
ORDER BY sla_breach_pct DESC
LIMIT 10;


-- ============================================================================
-- QUERY 4: Vehicle Type Fleet Efficiency & Speed-per-KM Audit
-- ============================================================================
SELECT
    vehicle_type,
    COUNT(*) AS total_orders,
    ROUND(AVG(distance_km), 2) AS avg_distance_km,
    ROUND(AVG(transit_time_min), 1) AS avg_transit_min,
    ROUND(AVG(transit_time_min / NULLIF(distance_km, 0)), 2) AS min_per_km,
    ROUND(100.0 * AVG(is_sla_breach), 2) AS sla_breach_pct
FROM fact_deliveries
GROUP BY vehicle_type
ORDER BY sla_breach_pct DESC;


-- ============================================================================
-- QUERY 5: Restaurant Preparation Delay Buckets (Kitchen Bottleneck Audit)
-- ============================================================================
SELECT
    CASE
        WHEN prep_time_min < 10 THEN '1. Fast Prep (<10 min)'
        WHEN prep_time_min BETWEEN 10 AND 14 THEN '2. Moderate Prep (10-14 min)'
        ELSE '3. Severe Kitchen Delay (15+ min)'
    END AS prep_tier,
    COUNT(*) AS total_orders,
    SUM(is_sla_breach) AS breached_orders,
    ROUND(100.0 * AVG(is_sla_breach), 2) AS sla_breach_pct,
    ROUND(AVG(prep_time_min), 1) AS avg_prep_min,
    ROUND(AVG(transit_time_min), 1) AS avg_transit_min
FROM fact_deliveries
GROUP BY prep_tier
ORDER BY prep_tier;


-- ============================================================================
-- QUERY 6: Isolate & Rank the Top 3 Operational Bottlenecks Driving Breaches
-- ============================================================================
WITH classified_breaches AS (
    SELECT
        order_id,
        city,
        peak_window,
        prep_time_min,
        transit_time_min,
        total_delivery_min,
        CASE
            WHEN prep_time_min >= 15 AND traffic_density IN ('High', 'Jam')
                THEN 'Compound Peak Overload (15+ min Kitchen Prep + High/Jam Traffic)'
            WHEN prep_time_min >= 15
                THEN 'Restaurant Kitchen Prep Bottleneck (15+ min Prep Delay)'
            WHEN traffic_density IN ('High', 'Jam') OR weather_condition IN ('Rainy', 'Stormy')
                THEN 'Road Congestion & Weather Transit Bottleneck'
            WHEN vehicle_type IN ('Bicycle', 'Electric_Scooter') AND distance_km >= 3.5
                THEN 'Sub-Optimal Fleet Dispatch (Low-Speed Vehicle on 3.5+ km Route)'
            ELSE 'Long-Distance Last-Mile Dispersion (>4.5 km)'
        END AS bottleneck_category
    FROM fact_deliveries
    WHERE is_sla_breach = 1
),
ranked_bottlenecks AS (
    SELECT
        bottleneck_category,
        COUNT(*) AS breach_volume,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_all_breaches,
        ROUND(AVG(prep_time_min), 1) AS avg_prep_min,
        ROUND(AVG(transit_time_min), 1) AS avg_transit_min,
        ROUND(AVG(total_delivery_min - 30), 1) AS avg_minutes_over_sla,
        DENSE_RANK() OVER (ORDER BY COUNT(*) DESC) AS bottleneck_rank
    FROM classified_breaches
    GROUP BY bottleneck_category
)
SELECT
    bottleneck_rank,
    bottleneck_category,
    breach_volume,
    pct_of_all_breaches,
    avg_prep_min,
    avg_transit_min,
    avg_minutes_over_sla
FROM ranked_bottlenecks
WHERE bottleneck_rank <= 3
ORDER BY bottleneck_rank;