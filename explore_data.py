#!/usr/bin/env python3
"""
Data exploration script for the cryptocurrency monitoring system.
This script provides easy ways to explore the collected data.
"""

import sys
from config import Config
from database.operations import CryptoDatabaseOperations
from utils.logger import CryptoLogger

def main():
    """Main exploration function."""
    config = Config()
    logger_setup = CryptoLogger('INFO')
    logger = logger_setup.get_logger(__name__)
    
    db_ops = CryptoDatabaseOperations(config)
    
    if not db_ops.health_check():
        print("❌ Database connection failed!")
        return 1
    
    print("🔍 Cryptocurrency Data Explorer")
    print("=" * 50)
    
    # Get recent alerts
    print("\n📊 Recent Alerts:")
    alerts = db_ops.get_recent_alerts(hours=24)
    if alerts:
        for alert in alerts[:10]:  # Show last 10 alerts
            print(f"  {alert['created_at']} - {alert['symbol']}: {alert['message']}")
    else:
        print("  No recent alerts found")
    
    # Get latest prices
    print("\n💰 Latest Prices:")
    cryptos = db_ops.get_all_cryptocurrencies()
    for crypto in cryptos[:10]:  # Show first 10
        latest = db_ops.get_latest_price(crypto['symbol'])
        if latest:
            change = latest.get('price_change_percentage_24h', 0)
            change_str = f"+{change:.2f}%" if change >= 0 else f"{change:.2f}%"
            print(f"  {crypto['symbol']}: ${latest['price_usd']:.2f} ({change_str})")
    
    # Get market statistics
    print("\n📈 Market Statistics:")
    stats = db_ops.get_cryptocurrency_stats('BTC', hours=24)
    if stats:
        print(f"  BTC 24h stats: Avg=${stats['avg_price']:.2f}, Volatility={stats['price_stddev']:.2f}")
    
    # Database health
    print(f"\n🏥 Database Health: {'✅ Healthy' if db_ops.health_check() else '❌ Issues'}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
