-- Useful SQL queries for exploring cryptocurrency monitoring data

-- Connect to the database:
-- psql -h localhost -U crypto_user -d crypto_monitor
-- Password: crypto_password

-- 1. View all cryptocurrencies in the system
SELECT * FROM cryptocurrencies ORDER BY symbol;

-- 2. Get the latest price for each cryptocurrency
SELECT 
    c.symbol,
    c.name,
    ph.price_usd,
    ph.price_change_percentage_24h,
    ph.volume_24h,
    ph.timestamp
FROM cryptocurrencies c
JOIN price_history ph ON c.id = ph.cryptocurrency_id
WHERE ph.timestamp = (
    SELECT MAX(timestamp) 
    FROM price_history ph2 
    WHERE ph2.cryptocurrency_id = c.id
)
ORDER BY ph.price_usd DESC;

-- 3. Get price history for a specific cryptocurrency (e.g., BTC)
SELECT 
    timestamp,
    price_usd,
    price_change_percentage_24h,
    volume_24h
FROM price_history ph
JOIN cryptocurrencies c ON ph.cryptocurrency_id = c.id
WHERE c.symbol = 'BTC'
ORDER BY timestamp DESC
LIMIT 10;

-- 4. View all recent alerts
SELECT 
    pa.created_at,
    c.symbol,
    c.name,
    pa.alert_type,
    pa.severity,
    pa.message,
    pa.change_percentage,
    pa.volume_change_percentage
FROM price_alerts pa
JOIN cryptocurrencies c ON pa.cryptocurrency_id = c.id
ORDER BY pa.created_at DESC
LIMIT 20;

-- 5. Get alerts by severity
SELECT 
    severity,
    COUNT(*) as alert_count
FROM price_alerts
GROUP BY severity
ORDER BY 
    CASE severity 
        WHEN 'critical' THEN 1
        WHEN 'high' THEN 2
        WHEN 'medium' THEN 3
        WHEN 'low' THEN 4
    END;

-- 6. Find cryptocurrencies with the highest price changes in the last 24 hours
SELECT 
    c.symbol,
    c.name,
    ph.price_usd,
    ph.price_change_percentage_24h,
    ph.timestamp
FROM cryptocurrencies c
JOIN price_history ph ON c.id = ph.cryptocurrency_id
WHERE ph.timestamp >= NOW() - INTERVAL '24 hours'
ORDER BY ABS(ph.price_change_percentage_24h) DESC
LIMIT 10;

-- 7. Get market statistics
SELECT 
    COUNT(DISTINCT cryptocurrency_id) as total_cryptocurrencies,
    COUNT(*) as total_price_records,
    MIN(timestamp) as earliest_record,
    MAX(timestamp) as latest_record
FROM price_history;

-- 8. Find the most volatile cryptocurrencies (highest standard deviation)
SELECT 
    c.symbol,
    c.name,
    STDDEV(ph.price_usd) as price_volatility,
    AVG(ph.price_usd) as avg_price,
    COUNT(*) as data_points
FROM cryptocurrencies c
JOIN price_history ph ON c.id = ph.cryptocurrency_id
WHERE ph.timestamp >= NOW() - INTERVAL '7 days'
GROUP BY c.id, c.symbol, c.name
HAVING COUNT(*) > 5
ORDER BY price_volatility DESC
LIMIT 10;

-- 9. Get recent critical alerts
SELECT 
    pa.created_at,
    c.symbol,
    pa.alert_type,
    pa.message,
    pa.change_percentage,
    pa.statistical_confidence
FROM price_alerts pa
JOIN cryptocurrencies c ON pa.cryptocurrency_id = c.id
WHERE pa.severity = 'critical'
ORDER BY pa.created_at DESC;

-- 10. Check database health and data freshness
SELECT 
    'Database Health Check' as check_type,
    CASE 
        WHEN MAX(timestamp) > NOW() - INTERVAL '1 hour' THEN 'HEALTHY'
        ELSE 'STALE DATA'
    END as status,
    MAX(timestamp) as last_update,
    COUNT(*) as total_records
FROM price_history;
