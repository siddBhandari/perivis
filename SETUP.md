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
