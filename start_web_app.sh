#!/bin/bash

# Start the Crypto Monitor Web Application

echo "🚀 Starting Crypto Monitor Web Application..."

# Check if PostgreSQL is running
if ! docker ps | grep -q crypto_monitor_db; then
    echo "❌ PostgreSQL database is not running. Starting it..."
    cd /home/ubuntu/sidd-personal/crypto_monitor
    docker-compose up -d
    sleep 5
fi

# Check if database is accessible
cd /home/ubuntu/sidd-personal/crypto_monitor
python3 -c "
from config import Config
from database.operations import CryptoDatabaseOperations
config = Config()
db = CryptoDatabaseOperations(config)
if db.health_check():
    print('✅ Database connection successful')
else:
    print('❌ Database connection failed')
    exit(1)
"

if [ $? -ne 0 ]; then
    echo "❌ Database connection failed. Please check your database setup."
    exit 1
fi

echo "✅ Database is ready"

# Start the web application
echo "🌐 Starting Flask web application on http://localhost:5000"
echo "📊 Dashboard will be available at: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the web application"
echo ""

python3 web_app.py
