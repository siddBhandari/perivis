#!/bin/bash

# Docker-based PostgreSQL setup for Cryptocurrency Monitoring System

set -e  # Exit on any error

echo "🐳 Setting up PostgreSQL with Docker..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker first."
    exit 1
fi

print_status "Docker is running"

# Stop and remove existing container if it exists
if docker ps -a --format 'table {{.Names}}' | grep -q "crypto_monitor_db"; then
    print_status "Stopping existing PostgreSQL container..."
    docker-compose down
fi

# Start PostgreSQL container
print_status "Starting PostgreSQL container..."
docker-compose up -d

# Wait for PostgreSQL to be ready
print_status "Waiting for PostgreSQL to be ready..."
timeout=60
counter=0
while ! docker exec crypto_monitor_db pg_isready -U crypto_user -d crypto_monitor > /dev/null 2>&1; do
    if [ $counter -ge $timeout ]; then
        print_error "PostgreSQL failed to start within $timeout seconds"
        exit 1
    fi
    sleep 2
    counter=$((counter + 2))
    echo -n "."
done
echo ""

print_status "PostgreSQL is ready!"

# Test database connection
print_status "Testing database connection..."
if docker exec crypto_monitor_db psql -U crypto_user -d crypto_monitor -c "SELECT 1;" > /dev/null 2>&1; then
    print_status "✅ Database connection successful"
else
    print_error "❌ Database connection failed"
    exit 1
fi

# Check if tables were created
print_status "Checking database schema..."
table_count=$(docker exec crypto_monitor_db psql -U crypto_user -d crypto_monitor -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';" | tr -d ' ')

if [ "$table_count" -ge 3 ]; then
    print_status "✅ Database schema initialized successfully ($table_count tables found)"
else
    print_warning "⚠️  Database schema may not be fully initialized ($table_count tables found)"
fi

# Update .env file with Docker database settings
if [ -f .env ]; then
    print_status "Updating .env file for Docker database..."
    sed -i 's/DB_HOST=.*/DB_HOST=localhost/' .env
    sed -i 's/DB_PORT=.*/DB_PORT=5432/' .env
    sed -i 's/DB_NAME=.*/DB_NAME=crypto_monitor/' .env
    sed -i 's/DB_USER=.*/DB_USER=crypto_user/' .env
    sed -i 's/DB_PASSWORD=.*/DB_PASSWORD=crypto_password/' .env
else
    print_status "Creating .env file for Docker database..."
    cat > .env << EOF
# Database Configuration (Docker)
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
fi

# Test the Python application
print_status "Testing Python application with Docker database..."
python3 -c "
from config import Config
from database.operations import CryptoDatabaseOperations
try:
    config = Config()
    db = CryptoDatabaseOperations(config)
    if db.health_check():
        print('✅ Python application can connect to database')
    else:
        print('❌ Python application database connection failed')
        exit(1)
except Exception as e:
    print(f'❌ Python application test failed: {e}')
    exit(1)
"

print_status "🎉 Docker PostgreSQL setup completed successfully!"
echo ""
echo "PostgreSQL is now running in Docker with the following details:"
echo "  - Host: localhost"
echo "  - Port: 5432"
echo "  - Database: crypto_monitor"
echo "  - User: crypto_user"
echo "  - Password: crypto_password"
echo ""
echo "Useful commands:"
echo "  - Stop database: docker-compose down"
echo "  - Start database: docker-compose up -d"
echo "  - View logs: docker-compose logs postgres"
echo "  - Connect to database: docker exec -it crypto_monitor_db psql -U crypto_user -d crypto_monitor"
echo ""
echo "You can now run the crypto monitor:"
echo "  python3 crypto_monitor.py --mock --verbose"
