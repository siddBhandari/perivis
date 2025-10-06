"""
Database operations for cryptocurrency monitoring system.
"""
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timedelta
from .connection import DatabaseConnection
from config import Config

logger = logging.getLogger(__name__)

class CryptoDatabaseOperations:
    """Handles all database operations for cryptocurrency data."""
    
    def __init__(self, config: Config):
        self.config = config
        self.db = DatabaseConnection(config)
    
    def get_cryptocurrency_id(self, symbol: str) -> Optional[int]:
        """Get cryptocurrency ID by symbol."""
        query = "SELECT id FROM cryptocurrencies WHERE symbol = %s"
        result = self.db.execute_query(query, (symbol,))
        return result[0]['id'] if result else None
    
    def insert_price_data(self, symbol: str, price_data: Dict) -> int:
        """Insert price data for a cryptocurrency."""
        crypto_id = self.get_cryptocurrency_id(symbol)
        if not crypto_id:
            logger.error(f"Cryptocurrency {symbol} not found in database")
            return None
        
        query = """
            INSERT INTO price_history 
            (cryptocurrency_id, price_usd, market_cap, volume_24h, 
             price_change_24h, price_change_percentage_24h, timestamp)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """
        
        params = (
            crypto_id,
            price_data.get('price'),
            price_data.get('market_cap'),
            price_data.get('volume_24h'),
            price_data.get('price_change_24h'),
            price_data.get('price_change_percentage_24h'),
            datetime.now()
        )
        
        return self.db.execute_insert(query, params)
    
    def get_latest_price(self, symbol: str) -> Optional[Dict]:
        """Get the latest price data for a cryptocurrency."""
        crypto_id = self.get_cryptocurrency_id(symbol)
        if not crypto_id:
            return None
        
        query = """
            SELECT * FROM price_history 
            WHERE cryptocurrency_id = %s 
            ORDER BY timestamp DESC 
            LIMIT 1
        """
        
        result = self.db.execute_query(query, (crypto_id,))
        return result[0] if result else None
    
    def get_price_history(self, symbol: str, hours: int = 24) -> List[Dict]:
        """Get price history for a cryptocurrency over specified hours."""
        crypto_id = self.get_cryptocurrency_id(symbol)
        if not crypto_id:
            return []
        
        query = """
            SELECT * FROM price_history 
            WHERE cryptocurrency_id = %s 
            AND timestamp >= %s
            ORDER BY timestamp DESC
        """
        
        since = datetime.now() - timedelta(hours=hours)
        return self.db.execute_query(query, (crypto_id, since))
    
    def create_alert(self, symbol: str, alert_data: Dict) -> int:
        """Create a price alert."""
        crypto_id = self.get_cryptocurrency_id(symbol)
        if not crypto_id:
            logger.error(f"Cryptocurrency {symbol} not found in database")
            return None
        
        query = """
            INSERT INTO price_alerts 
            (cryptocurrency_id, alert_type, previous_price, current_price, 
             change_percentage, volume_change_percentage, message, severity)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """
        
        params = (
            crypto_id,
            alert_data.get('alert_type'),
            alert_data.get('previous_price'),
            alert_data.get('current_price'),
            alert_data.get('change_percentage'),
            alert_data.get('volume_change_percentage'),
            alert_data.get('message'),
            alert_data.get('severity', 'medium')
        )
        
        return self.db.execute_insert(query, params)
    
    def get_recent_alerts(self, hours: int = 24) -> List[Dict]:
        """Get recent alerts within specified hours."""
        query = """
            SELECT pa.*, c.symbol, c.name 
            FROM price_alerts pa
            JOIN cryptocurrencies c ON pa.cryptocurrency_id = c.id
            WHERE pa.created_at >= %s
            ORDER BY pa.created_at DESC
        """
        
        since = datetime.now() - timedelta(hours=hours)
        return self.db.execute_query(query, (since,))
    
    def mark_alert_processed(self, alert_id: int) -> bool:
        """Mark an alert as processed."""
        query = "UPDATE price_alerts SET is_processed = TRUE WHERE id = %s"
        affected_rows = self.db.execute_update(query, (alert_id,))
        return affected_rows > 0
    
    def get_cryptocurrency_stats(self, symbol: str, hours: int = 24) -> Optional[Dict]:
        """Get statistical data for a cryptocurrency over specified hours."""
        crypto_id = self.get_cryptocurrency_id(symbol)
        if not crypto_id:
            return None
        
        query = """
            SELECT 
                AVG(price_usd) as avg_price,
                MIN(price_usd) as min_price,
                MAX(price_usd) as max_price,
                STDDEV(price_usd) as price_stddev,
                AVG(volume_24h) as avg_volume,
                COUNT(*) as data_points
            FROM price_history 
            WHERE cryptocurrency_id = %s 
            AND timestamp >= %s
        """
        
        since = datetime.now() - timedelta(hours=hours)
        result = self.db.execute_query(query, (crypto_id, since))
        return result[0] if result else None
    
    def cleanup_old_data(self, days: int = 30) -> int:
        """Clean up old price history data."""
        query = """
            DELETE FROM price_history 
            WHERE timestamp < %s
        """
        
        cutoff_date = datetime.now() - timedelta(days=days)
        return self.db.execute_update(query, (cutoff_date,))
    
    def get_all_cryptocurrencies(self) -> List[Dict]:
        """Get all cryptocurrencies from the database."""
        query = "SELECT * FROM cryptocurrencies ORDER BY symbol"
        return self.db.execute_query(query)
    
    def health_check(self) -> bool:
        """Check database health."""
        return self.db.health_check()
