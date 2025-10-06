# Cryptocurrency Price Monitoring System

A robust Python-based system that monitors cryptocurrency prices, detects anomalous movements, and stores data in PostgreSQL. Designed to run as a cron job every 15 minutes.

## Features

- **Real-time Price Monitoring**: Fetches prices for 20 major cryptocurrencies using CoinMarketCap API
- **Anomaly Detection**: Advanced algorithms to detect price spikes, volume anomalies, and statistical outliers
- **Database Storage**: PostgreSQL integration with proper indexing and data retention
- **Alert System**: Configurable alerts for significant price movements
- **Market Sentiment Analysis**: Overall market trend analysis
- **Robust Error Handling**: Comprehensive logging and error recovery
- **Mock Mode**: Testing capabilities without API calls

## Architecture Decisions

### Database Choice: PostgreSQL
- **Rationale**: Robust ACID compliance, excellent performance for time-series data, strong indexing capabilities
- **Schema Design**: Normalized structure with separate tables for cryptocurrencies, price history, and alerts
- **Indexing Strategy**: Optimized indexes on timestamp and cryptocurrency_id for fast queries

### API Choice: CoinMarketCap
- **Rationale**: Reliable, comprehensive data, good rate limits, industry standard
- **Fallback**: Mock data fetcher for testing and development

### Anomaly Detection Strategy
- **Multi-layered Approach**: Price changes, volume spikes, and statistical outliers
- **Configurable Thresholds**: Adjustable sensitivity for different alert types
- **Severity Levels**: Low, medium, high, critical based on magnitude of change
- **Statistical Confidence**: Z-score analysis for outlier detection

### Code Structure
- **Modular Design**: Separate modules for database, services, and utilities
- **Configuration Management**: Environment-based configuration with sensible defaults
- **Error Handling**: Centralized error handling with context-aware recovery
- **Logging**: Structured logging with rotation and different levels

## Installation

### Prerequisites

1. **Python 3.8+**
2. **PostgreSQL 12+**
3. **CoinMarketCap API Key** (optional, for real data)
## Crypto Monitor — End‑to‑End Setup Guide

A complete guide to set up the database, API/monitoring jobs, and the web dashboard.

### 1) Prerequisites
- **OS**: Linux/macOS (Windows via WSL)
- **Python**: 3.8+
- **Pip**: latest
- **Docker & Docker Compose**: for containerized PostgreSQL

Verify tools:
```bash
python3 --version
pip3 --version
docker --version
docker compose version || docker-compose --version
```

### 2) Get the code and install Python dependencies
```bash
cd /home/ubuntu/sidd-personal/crypto_monitor
pip3 install -r requirements.txt
```

### 3) Configure environment
Create your `.env` (Docker setup can also create/update this automatically):
```bash
cp .env.example .env
# Edit .env to set DB_*, optional COINMARKETCAP_API_KEY, thresholds, etc.
```
Key variables:
- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`
- `COINMARKETCAP_API_KEY` (optional; mock mode used if not provided)
- `PRICE_CHANGE_THRESHOLD`, `VOLUME_CHANGE_THRESHOLD`

### 4) Database setup (choose ONE)

#### Option A — Docker (recommended)
This will start PostgreSQL in Docker, wait for readiness, validate connectivity, and write sane defaults to `.env`.
```bash
cd /home/ubuntu/sidd-personal/crypto_monitor
./docker_setup.sh
```
What it does:
- Starts container stack (`crypto_monitor_db`) via Compose
- Waits for readiness and tests `psql`
- Updates/creates `.env` with `localhost:5432`, `crypto_monitor/crypto_user/crypto_password`
- Verifies the Python app can connect

Useful Docker commands:
```bash
docker-compose up -d
docker-compose down
docker-compose logs postgres
# psql shell into container
docker exec -it crypto_monitor_db psql -U crypto_user -d crypto_monitor
```

#### Option B — Native PostgreSQL
If you prefer a local Postgres installation:
```bash
# Create DB and user
sudo -u postgres createdb crypto_monitor
sudo -u postgres createuser -P crypto_user
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE crypto_monitor TO crypto_user;"

# Initialize schema
sudo -u postgres psql -d crypto_monitor -f database/schema.sql
```
Set your `.env` to match your local credentials.

### 5) Verify database connectivity (optional)
```bash
python3 -c "from config import Config; from database.operations import CryptoDatabaseOperations as Op; c=Config(); print('DB health:', Op(c).health_check())"
```

### 6) Start the web app
This script ensures the DB is up, checks connectivity, and launches Flask on port 5000.
```bash
cd /home/ubuntu/sidd-personal/crypto_monitor
./start_web_app.sh
```
Open the dashboard: `http://localhost:5000`

### 7) Run monitoring jobs (API)
- Basic monitoring (real API if key provided, otherwise use `--mock`):
```bash
python3 crypto_monitor.py --verbose
# or
python3 crypto_monitor.py --mock --verbose
```
- With web integration (broadcasts updates to the dashboard in real time):
```bash
python3 crypto_monitor_with_web.py --verbose
```
- Optional: run every 15 minutes via cron:
```bash
crontab -e
# Add a line (adjust path if needed):
*/15 * * * * cd /home/ubuntu/sidd-personal/crypto_monitor && /usr/bin/python3 crypto_monitor.py >> /var/log/crypto_monitor.log 2>&1
```

### 8) API endpoints (served by the web app)
Quick checks from another terminal once the web app is running:
```bash
curl -s http://localhost:5000/api/latest-prices | jq '.'
curl -s "http://localhost:5000/api/alerts?hours=24" | jq '.'
curl -s "http://localhost:5000/api/price-history/BTC?hours=24" | jq '.'
curl -s http://localhost:5000/api/market-sentiment | jq '.'
```

### 9) Troubleshooting
- **Web not loading**:
  - Check server running: `ps aux | grep web_app.py`
  - Verify port: `ss -tlnp | grep 5000`
  - See logs: `logs/` directory and terminal output
- **DB issues**:
  - Docker: `docker-compose logs postgres`
  - Local: check service status and credentials in `.env`
  - Quick health test (see step 5)
- **No real‑time updates**:
  - Ensure `crypto_monitor_with_web.py` is running
  - Check browser console for WebSocket errors
- **Missing data**:
  - Run a manual cycle: `python3 crypto_monitor.py --verbose`

### 10) Useful paths and scripts
- Project root: `/home/ubuntu/sidd-personal/crypto_monitor`
- Start DB (Docker): `./docker_setup.sh`
- Start web app: `./start_web_app.sh`
- Monitor (API): `crypto_monitor.py`, `crypto_monitor_with_web.py`
- Schema: `database/schema.sql`
- Logs: `logs/`

### 11) Uninstall/Cleanup (Docker)
```bash
cd /home/ubuntu/sidd-personal/crypto_monitor
docker-compose down -v  # removes containers + volumes (data!)
```

You're ready to monitor crypto prices with real‑time alerts and a live dashboard.


### Monitoring Thresholds

- **Price Change Threshold**: Default 10% - flags significant price movements
- **Volume Change Threshold**: Default 50% - flags unusual trading volume
- **Statistical Outlier**: Z-score > 3 - flags statistical anomalies

## Usage

### Basic Monitoring

```bash
# Run with real API data
python crypto_monitor.py

# Run with mock data (for testing)
python crypto_monitor.py --mock

# Verbose logging
python crypto_monitor.py --verbose
```

### Utility Commands

```bash
# Show recent alerts
python crypto_monitor.py --alerts

# Clean up old data (older than 30 days)
python crypto_monitor.py --cleanup
```

### Cron Job Setup

Add to your crontab to run every 15 minutes:

```bash
# Edit crontab
crontab -e

# Add this line (adjust path as needed)
*/15 * * * * cd /home/ubuntu/sidd-personal/crypto_monitor && /usr/bin/python3 crypto_monitor.py >> /var/log/crypto_monitor.log 2>&1
```

## Database Schema

### Tables

1. **cryptocurrencies**: Master list of tracked cryptocurrencies
2. **price_history**: Time-series price data with market metrics
3. **price_alerts**: Anomaly alerts with severity and processing status

### Key Indexes

- `idx_price_history_crypto_timestamp`: Fast queries by cryptocurrency and time
- `idx_price_alerts_processed`: Efficient alert processing queries

## Anomaly Detection

### Detection Methods

1. **Price Movement Analysis**:
   - Compares current price to recent average
   - Flags movements exceeding configured threshold
   - Calculates severity based on magnitude

2. **Volume Analysis**:
   - Monitors 24h trading volume changes
   - Flags unusual volume spikes or drops
   - Separate threshold for volume anomalies

3. **Statistical Outlier Detection**:
   - Z-score analysis on recent price data
   - Flags prices more than 3 standard deviations from mean
   - Provides statistical confidence scores

### Alert Types

- `price_spike`: Significant price increase
- `price_drop`: Significant price decrease
- `volume_spike`: Unusual trading volume
- `statistical_outlier`: Statistical anomaly

### Severity Levels

- **Low**: Minor anomalies (5-10% changes)
- **Medium**: Moderate anomalies (10-15% changes)
- **High**: Significant anomalies (15-25% changes)
- **Critical**: Major anomalies (>25% changes)

## Monitoring and Maintenance

### Log Files

- Location: `logs/crypto_monitor_YYYYMMDD.log`
- Rotation: 10MB max size, 5 backup files
- Levels: INFO (default), DEBUG (with --verbose)

### Data Retention

- Price history: 30 days (configurable)
- Alerts: Indefinite (for analysis)
- Automatic cleanup with `--cleanup` flag

### Health Checks

- Database connection validation
- API connectivity testing
- Performance metrics logging

## Error Handling

### Recovery Strategies

- **API Failures**: Graceful degradation, retry logic
- **Database Errors**: Connection retry, transaction rollback
- **Data Validation**: Skip invalid records, continue processing

### Logging

- Structured error logging with context
- Performance metrics tracking
- Anomaly detection logging

## Testing

### Mock Mode

```bash
# Test without API calls
python crypto_monitor.py --mock --verbose
```

### Database Testing

```bash
# Test database operations
python -c "
from config import Config
from database.operations import CryptoDatabaseOperations
config = Config()
db = CryptoDatabaseOperations(config)
print('Database health:', db.health_check())
"
```

## Performance Considerations

### Optimizations

- **Batch Processing**: Efficient database operations
- **Indexing**: Optimized database indexes
- **Connection Pooling**: Reused database connections
- **Rate Limiting**: Respectful API usage

### Scalability

- **Modular Design**: Easy to extend with new cryptocurrencies
- **Configurable Thresholds**: Adjustable sensitivity
- **Database Partitioning**: Ready for time-series partitioning

## Security

### Best Practices

- **Environment Variables**: Sensitive data in .env files
- **Database Credentials**: Secure connection strings
- **API Keys**: Protected API key storage
- **Logging**: No sensitive data in logs

## Troubleshooting

### Common Issues

1. **Database Connection Failed**:
   - Check PostgreSQL service status
   - Verify credentials in .env file
   - Ensure database exists

2. **API Rate Limiting**:
   - Check API key validity
   - Monitor rate limit usage
   - Use mock mode for testing

3. **No Anomalies Detected**:
   - Check threshold configuration
   - Verify historical data exists
   - Review logging for errors

### Debug Mode

```bash
# Enable detailed logging
python crypto_monitor.py --verbose --mock
```

## Future Enhancements

### Potential Improvements

1. **Additional Data Sources**: Multiple API providers for redundancy
2. **Machine Learning**: Advanced anomaly detection algorithms
3. **Real-time Alerts**: Email/SMS notifications
4. **Web Dashboard**: Real-time monitoring interface
5. **Portfolio Tracking**: Personal portfolio monitoring
6. **Market Analysis**: Technical indicators and trends

## License

This project is open source and available under the MIT License.
