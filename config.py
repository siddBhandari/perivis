"""
Configuration management for the cryptocurrency monitoring system.
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the crypto monitoring system."""
    
    # Database configuration
    DB_HOST: str = os.getenv('DB_HOST', 'localhost')
    DB_PORT: int = int(os.getenv('DB_PORT', '5432'))
    DB_NAME: str = os.getenv('DB_NAME', 'crypto_monitor')
    DB_USER: str = os.getenv('DB_USER', 'postgres')
    DB_PASSWORD: str = os.getenv('DB_PASSWORD', '')
    
    # API configuration
    COINMARKETCAP_API_KEY: Optional[str] = os.getenv('COINMARKETCAP_API_KEY')
    
    # Monitoring thresholds
    PRICE_CHANGE_THRESHOLD: float = float(os.getenv('PRICE_CHANGE_THRESHOLD', '10.0'))
    VOLUME_CHANGE_THRESHOLD: float = float(os.getenv('VOLUME_CHANGE_THRESHOLD', '50.0'))
    
    # Alert configuration
    ALERT_EMAIL: Optional[str] = os.getenv('ALERT_EMAIL')
    
    # Cryptocurrencies to monitor (major ones)
    CRYPTOCURRENCIES = [
        'BTC', 'ETH', 'BNB', 'XRP', 'ADA', 'SOL', 'DOGE', 'DOT', 'MATIC', 'AVAX',
        'LINK', 'UNI', 'LTC', 'ATOM', 'XLM', 'BCH', 'FIL', 'TRX', 'ETC', 'ALGO'
    ]
    
    @property
    def database_url(self) -> str:
        """Generate database connection URL."""
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
