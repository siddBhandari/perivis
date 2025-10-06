-- Database schema for cryptocurrency monitoring system

-- Create database (run this manually if needed)
-- CREATE DATABASE crypto_monitor;

-- Create tables
CREATE TABLE IF NOT EXISTS cryptocurrencies (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    coinmarketcap_id INTEGER UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS price_history (
    id SERIAL PRIMARY KEY,
    cryptocurrency_id INTEGER REFERENCES cryptocurrencies(id),
    price_usd DECIMAL(20, 8) NOT NULL,
    market_cap DECIMAL(20, 2),
    volume_24h DECIMAL(20, 2),
    price_change_24h DECIMAL(8, 4),
    price_change_percentage_24h DECIMAL(8, 4),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS price_alerts (
    id SERIAL PRIMARY KEY,
    cryptocurrency_id INTEGER REFERENCES cryptocurrencies(id),
    alert_type VARCHAR(50) NOT NULL, -- 'price_spike', 'volume_spike', 'price_drop'
    previous_price DECIMAL(20, 8),
    current_price DECIMAL(20, 8),
    change_percentage DECIMAL(8, 4),
    volume_change_percentage DECIMAL(8, 4),
    message TEXT,
    severity VARCHAR(20) DEFAULT 'medium', -- 'low', 'medium', 'high', 'critical'
    is_processed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_price_history_crypto_timestamp ON price_history(cryptocurrency_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_price_history_timestamp ON price_history(timestamp);
CREATE INDEX IF NOT EXISTS idx_price_alerts_processed ON price_alerts(is_processed);
CREATE INDEX IF NOT EXISTS idx_price_alerts_created_at ON price_alerts(created_at);

-- Insert major cryptocurrencies
INSERT INTO cryptocurrencies (symbol, name, coinmarketcap_id) VALUES
    ('BTC', 'Bitcoin', 1),
    ('ETH', 'Ethereum', 1027),
    ('BNB', 'BNB', 1839),
    ('XRP', 'XRP', 52),
    ('ADA', 'Cardano', 2010),
    ('SOL', 'Solana', 5426),
    ('DOGE', 'Dogecoin', 74),
    ('DOT', 'Polkadot', 6636),
    ('MATIC', 'Polygon', 3890),
    ('AVAX', 'Avalanche', 5805),
    ('LINK', 'Chainlink', 1975),
    ('UNI', 'Uniswap', 7083),
    ('LTC', 'Litecoin', 2),
    ('ATOM', 'Cosmos', 3794),
    ('XLM', 'Stellar', 512),
    ('BCH', 'Bitcoin Cash', 1831),
    ('FIL', 'Filecoin', 2280),
    ('TRX', 'TRON', 1958),
    ('ETC', 'Ethereum Classic', 1321),
    ('ALGO', 'Algorand', 4030)
ON CONFLICT (symbol) DO NOTHING;
