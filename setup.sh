#!/bin/bash

# Cryptocurrency Monitoring System Setup Script
# This script sets up the environment and database for the crypto monitoring system

set -e  # Exit on any error

echo "🚀 Setting up Cryptocurrency Monitoring System..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

print_status "Python 3 found: $(python3 --version)"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    print_error "pip3 is not installed. Please install pip3."
    exit 1
fi

print_status "pip3 found: $(pip3 --version)"

# Install Python dependencies
print_status "Installing Python dependencies..."
pip3 install -r requirements.txt

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    print_warning "PostgreSQL is not installed. Installing PostgreSQL..."
    
    # Update package list
    sudo apt update
    
    # Install PostgreSQL
    sudo apt install -y postgresql postgresql-contrib
    
    # Start and enable PostgreSQL service
    sudo systemctl start postgresql
    sudo systemctl enable postgresql
    
    print_status "PostgreSQL installed and started"
else
    print_status "PostgreSQL found: $(psql --version)"
fi

# Check if PostgreSQL service is running
if ! sudo systemctl is-active --quiet postgresql; then
    print_status "Starting PostgreSQL service..."
    sudo systemctl start postgresql
fi

# Create database and user
print_status "Setting up database..."

# Create database
sudo -u postgres psql -c "CREATE DATABASE crypto_monitor;" 2>/dev/null || print_warning "Database crypto_monitor already exists"

# Create user (optional)
sudo -u postgres psql -c "CREATE USER crypto_user WITH PASSWORD 'crypto_password';" 2>/dev/null || print_warning "User crypto_user already exists"

# Grant permissions
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE crypto_monitor TO crypto_user;" 2>/dev/null || print_warning "Permissions already granted"

# Initialize database schema
print_status "Initializing database schema..."
sudo -u postgres psql -d crypto_monitor -f database/schema.sql

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    print_status "Creating .env configuration file..."
    cat > .env << EOF
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=crypto_monitor
DB_USER=crypto_user
DB_PASSWORD=crypto_password

# API Configuration (optional - will use mock data if not provided)
COINMARKETCAP_API_KEY=

# Monitoring Configuration
PRICE_CHANGE_THRESHOLD=10.0
VOLUME_CHANGE_THRESHOLD=50.0
ALERT_EMAIL=
EOF
    print_warning "Please edit .env file with your actual database credentials and API key"
else
    print_status ".env file already exists"
fi

# Create logs directory
mkdir -p logs
print_status "Created logs directory"

# Test the installation
print_status "Testing installation..."

# Test database connection
python3 -c "
from config import Config
from database.operations import CryptoDatabaseOperations
try:
    config = Config()
    db = CryptoDatabaseOperations(config)
    if db.health_check():
        print('✅ Database connection successful')
    else:
        print('❌ Database connection failed')
        exit(1)
except Exception as e:
    print(f'❌ Database test failed: {e}')
    exit(1)
"

# Test mock mode
python3 -c "
from config import Config
from services.price_fetcher import MockPriceFetcher
try:
    config = Config()
    fetcher = MockPriceFetcher(config)
    prices = fetcher.fetch_crypto_prices(['BTC', 'ETH'])
    if prices:
        print('✅ Mock price fetcher working')
    else:
        print('❌ Mock price fetcher failed')
        exit(1)
except Exception as e:
    print(f'❌ Mock fetcher test failed: {e}')
    exit(1)
"

print_status "🎉 Setup completed successfully!"

echo ""
echo "Next steps:"
echo "1. Edit .env file with your database credentials and API key (optional)"
echo "2. Test the system: python3 crypto_monitor.py --mock --verbose"
echo "3. Set up cron job for regular monitoring:"
echo "   crontab -e"
echo "   Add: */15 * * * * cd $(pwd) && /usr/bin/python3 crypto_monitor.py >> /var/log/crypto_monitor.log 2>&1"
echo ""
echo "For more information, see README.md"
