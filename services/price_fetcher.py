"""
Cryptocurrency price fetching service using CoinMarketCap API.
"""
import requests
import time
import logging
from typing import Dict, List, Optional
from config import Config

logger = logging.getLogger(__name__)

class PriceFetcher:
    """Fetches cryptocurrency prices from CoinMarketCap API."""
    
    def __init__(self, config: Config):
        self.config = config
        self.base_url = "https://pro-api.coinmarketcap.com/v1"
        self.headers = {
            'Accepts': 'application/json',
            'X-CMC_PRO_API_KEY': config.COINMARKETCAP_API_KEY,
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def fetch_crypto_prices(self, symbols: List[str]) -> Dict[str, Dict]:
        """
        Fetch current prices for multiple cryptocurrencies.
        
        Args:
            symbols: List of cryptocurrency symbols to fetch
            
        Returns:
            Dictionary mapping symbol to price data
        """
        if not self.config.COINMARKETCAP_API_KEY:
            logger.error("CoinMarketCap API key not configured")
            return {}
        
        try:
            # Convert symbols to comma-separated string
            symbol_string = ','.join(symbols)
            
            url = f"{self.base_url}/cryptocurrency/quotes/latest"
            params = {
                'symbol': symbol_string,
                'convert': 'USD'
            }
            
            logger.info(f"Fetching prices for {len(symbols)} cryptocurrencies")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return self._parse_price_data(data)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch prices: {e}")
            return {}
        except Exception as e:
            logger.error(f"Unexpected error fetching prices: {e}")
            return {}
    
    def _parse_price_data(self, api_response: Dict) -> Dict[str, Dict]:
        """Parse API response into standardized format."""
        parsed_data = {}
        
        if 'data' not in api_response:
            logger.error("Invalid API response format")
            return parsed_data
        
        for symbol, crypto_data in api_response['data'].items():
            try:
                quote = crypto_data['quote']['USD']
                # Calculate price change in USD (since API only provides percentage)
                current_price = float(quote['price'])
                percent_change = float(quote['percent_change_24h']) if quote['percent_change_24h'] else 0
                price_change_24h = current_price * (percent_change / 100) if percent_change else 0
                
                parsed_data[symbol] = {
                    'symbol': symbol,
                    'name': crypto_data['name'],
                    'price': current_price,
                    'market_cap': float(quote['market_cap']) if quote['market_cap'] else None,
                    'volume_24h': float(quote['volume_24h']) if quote['volume_24h'] else None,
                    'price_change_24h': price_change_24h,
                    'price_change_percentage_24h': percent_change,
                    'last_updated': quote['last_updated']
                }
            except (KeyError, ValueError, TypeError) as e:
                logger.error(f"Error parsing data for {symbol}: {e}")
                continue
        
        logger.info(f"Successfully parsed {len(parsed_data)} cryptocurrency prices")
        return parsed_data
    
    def fetch_single_crypto_price(self, symbol: str) -> Optional[Dict]:
        """Fetch price for a single cryptocurrency."""
        result = self.fetch_crypto_prices([symbol])
        return result.get(symbol)
    
    def test_api_connection(self) -> bool:
        """Test if the API connection is working."""
        try:
            url = f"{self.base_url}/key/info"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            logger.info("API connection test successful")
            return True
        except Exception as e:
            logger.error(f"API connection test failed: {e}")
            return False


class MockPriceFetcher:
    """Mock price fetcher for testing without API calls."""
    
    def __init__(self, config: Config):
        self.config = config
        self.mock_prices = {
            'BTC': {'price': 45000.0, 'market_cap': 850000000000, 'volume_24h': 25000000000},
            'ETH': {'price': 3000.0, 'market_cap': 360000000000, 'volume_24h': 15000000000},
            'BNB': {'price': 320.0, 'market_cap': 50000000000, 'volume_24h': 2000000000},
            'XRP': {'price': 0.52, 'market_cap': 28000000000, 'volume_24h': 2000000000},
            'ADA': {'price': 0.45, 'market_cap': 15000000000, 'volume_24h': 800000000},
            'SOL': {'price': 95.0, 'market_cap': 40000000000, 'volume_24h': 3000000000},
            'DOGE': {'price': 0.08, 'market_cap': 11000000000, 'volume_24h': 500000000},
            'DOT': {'price': 6.5, 'market_cap': 8000000000, 'volume_24h': 400000000},
            'MATIC': {'price': 0.85, 'market_cap': 8000000000, 'volume_24h': 600000000},
            'AVAX': {'price': 35.0, 'market_cap': 13000000000, 'volume_24h': 800000000},
            'LINK': {'price': 14.5, 'market_cap': 8000000000, 'volume_24h': 500000000},
            'UNI': {'price': 6.2, 'market_cap': 4000000000, 'volume_24h': 200000000},
            'LTC': {'price': 72.0, 'market_cap': 5400000000, 'volume_24h': 400000000},
            'ATOM': {'price': 8.5, 'market_cap': 3000000000, 'volume_24h': 150000000},
            'XLM': {'price': 0.12, 'market_cap': 3500000000, 'volume_24h': 200000000},
            'BCH': {'price': 240.0, 'market_cap': 4500000000, 'volume_24h': 300000000},
            'FIL': {'price': 4.2, 'market_cap': 2000000000, 'volume_24h': 100000000},
            'TRX': {'price': 0.11, 'market_cap': 10000000000, 'volume_24h': 400000000},
            'ETC': {'price': 18.5, 'market_cap': 2500000000, 'volume_24h': 150000000},
            'ALGO': {'price': 0.15, 'market_cap': 1200000000, 'volume_24h': 80000000},
        }
    
    def fetch_crypto_prices(self, symbols: List[str]) -> Dict[str, Dict]:
        """Return mock price data."""
        result = {}
        for symbol in symbols:
            if symbol in self.mock_prices:
                base_data = self.mock_prices[symbol]
                # Add some random variation to simulate real price changes
                import random
                variation = random.uniform(-0.05, 0.05)  # ±5% variation
                price = base_data['price'] * (1 + variation)
                
                result[symbol] = {
                    'symbol': symbol,
                    'name': f"{symbol} Coin",
                    'price': price,
                    'market_cap': base_data['market_cap'],
                    'volume_24h': base_data['volume_24h'],
                    'price_change_24h': price - base_data['price'],
                    'price_change_percentage_24h': variation * 100,
                    'last_updated': time.strftime('%Y-%m-%dT%H:%M:%S.000Z')
                }
        return result
    
    def test_api_connection(self) -> bool:
        """Mock API connection test."""
        return True
