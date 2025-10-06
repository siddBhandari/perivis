#!/usr/bin/env python3
"""
Enhanced Cryptocurrency Price Monitoring System with Web Integration
This version can broadcast updates to the Flask web application.
"""

import argparse
import sys
import time
from datetime import datetime
from typing import Dict, List

# Import our modules
from config import Config
from database.operations import CryptoDatabaseOperations
from services.price_fetcher import PriceFetcher, MockPriceFetcher
from services.anomaly_detector import AnomalyDetector
from utils.logger import CryptoLogger, ErrorHandler

# Web integration
try:
    from flask_socketio import SocketIO
    import socketio
    WEB_INTEGRATION_AVAILABLE = True
except ImportError:
    WEB_INTEGRATION_AVAILABLE = False
    print("Warning: Flask-SocketIO not available. Web integration disabled.")

class CryptoMonitorWithWeb:
    """Enhanced cryptocurrency monitoring system with web integration."""
    
    def __init__(self, config: Config, use_mock: bool = False, verbose: bool = False, web_port: int = 5000):
        self.config = config
        self.use_mock = use_mock
        self.verbose = verbose
        self.web_port = web_port
        
        # Set up logging
        log_level = 'DEBUG' if verbose else 'INFO'
        self.logger_setup = CryptoLogger(log_level)
        self.logger = self.logger_setup.get_logger(__name__)
        
        # Initialize components
        self.db_ops = CryptoDatabaseOperations(config)
        self.price_fetcher = MockPriceFetcher(config) if use_mock else PriceFetcher(config)
        self.anomaly_detector = AnomalyDetector(config)
        
        # Web integration
        self.web_socket = None
        if WEB_INTEGRATION_AVAILABLE:
            self.setup_web_integration()
        
        self.logger.info("Enhanced cryptocurrency monitoring system initialized")
    
    def setup_web_integration(self):
        """Set up web socket connection for broadcasting updates."""
        try:
            self.web_socket = socketio.Client()
            
            @self.web_socket.event
            def connect():
                self.logger.info("Connected to web application")
            
            @self.web_socket.event
            def disconnect():
                self.logger.info("Disconnected from web application")
            
            # Try to connect to the web app
            try:
                self.web_socket.connect(f'http://localhost:{self.web_port}')
                self.logger.info("Web integration enabled")
            except Exception as e:
                self.logger.warning(f"Could not connect to web application: {e}")
                self.web_socket = None
                
        except Exception as e:
            self.logger.warning(f"Web integration setup failed: {e}")
            self.web_socket = None
    
    def broadcast_to_web(self, data: Dict):
        """Broadcast data to connected web clients."""
        if self.web_socket and self.web_socket.connected:
            try:
                self.web_socket.emit('price_update', data)
                self.logger.debug("Data broadcasted to web application")
            except Exception as e:
                self.logger.error(f"Failed to broadcast to web: {e}")
    
    def run_monitoring_cycle(self) -> bool:
        """
        Run a complete monitoring cycle with web broadcasting.
        
        Returns:
            True if cycle completed successfully, False otherwise
        """
        start_time = time.time()
        self.logger.info("Starting monitoring cycle")
        
        try:
            # Check database health
            if not self.db_ops.health_check():
                self.logger.error("Database health check failed")
                return False
            
            # Test API connection (if not using mock)
            if not self.use_mock and not self.price_fetcher.test_api_connection():
                self.logger.error("API connection test failed")
                return False
            
            # Fetch current prices
            current_prices = self._fetch_current_prices()
            if not current_prices:
                self.logger.error("Failed to fetch current prices")
                return False
            
            # Store prices in database
            stored_count = self._store_prices(current_prices)
            self.logger.info(f"Stored {stored_count} price records")
            
            # Detect anomalies
            anomalies_detected = self._detect_and_store_anomalies(current_prices)
            self.logger.info(f"Detected {anomalies_detected} anomalies")
            
            # Analyze market sentiment
            sentiment = self.anomaly_detector.analyze_market_sentiment(current_prices)
            self.logger.info(f"Market sentiment: {sentiment['sentiment']} (confidence: {sentiment['confidence']:.2f})")
            
            # Broadcast to web application
            self._broadcast_update(current_prices, anomalies_detected, sentiment)
            
            # Log performance metrics
            duration = time.time() - start_time
            self.logger_setup.log_performance_metrics(
                self.logger, "monitoring_cycle", duration, stored_count
            )
            
            self.logger.info("Monitoring cycle completed successfully")
            return True
            
        except Exception as e:
            ErrorHandler.handle_general_error(e, "monitoring_cycle")
            return False
    
    def _fetch_current_prices(self) -> Dict[str, Dict]:
        """Fetch current prices for all configured cryptocurrencies."""
        try:
            self.logger.info(f"Fetching prices for {len(self.config.CRYPTOCURRENCIES)} cryptocurrencies")
            prices = self.price_fetcher.fetch_crypto_prices(self.config.CRYPTOCURRENCIES)
            
            if self.verbose:
                for symbol, data in prices.items():
                    price = data.get('price', 0)
                    change_pct = data.get('price_change_percentage_24h', 0)
                    self.logger_setup.log_price_update(self.logger, symbol, price, change_pct)
            
            return prices
            
        except Exception as e:
            ErrorHandler.handle_api_error(e, "price_fetching")
            return {}
    
    def _store_prices(self, prices: Dict[str, Dict]) -> int:
        """Store price data in the database."""
        stored_count = 0
        
        for symbol, price_data in prices.items():
            try:
                price_id = self.db_ops.insert_price_data(symbol, price_data)
                if price_id:
                    stored_count += 1
                else:
                    self.logger.warning(f"Failed to store price data for {symbol}")
                    
            except Exception as e:
                ErrorHandler.handle_database_error(e, f"storing_price_data_{symbol}")
                continue
        
        return stored_count
    
    def _detect_and_store_anomalies(self, current_prices: Dict[str, Dict]) -> int:
        """Detect anomalies and store them in the database."""
        anomalies_detected = 0
        
        for symbol, current_data in current_prices.items():
            try:
                # Get historical data for anomaly detection
                historical_data = self.db_ops.get_price_history(symbol, hours=24)
                
                if not historical_data:
                    continue
                
                # Detect anomalies
                anomalies = self.anomaly_detector.detect_anomalies(current_data, historical_data)
                
                # Store anomalies
                for anomaly in anomalies:
                    try:
                        alert_id = self.db_ops.create_alert(symbol, anomaly)
                        if alert_id:
                            anomalies_detected += 1
                            self.logger_setup.log_anomaly(self.logger, symbol, anomaly)
                            
                            # Log additional details for critical alerts
                            if anomaly['severity'] in ['high', 'critical']:
                                self.logger.warning(
                                    f"CRITICAL ALERT - {symbol}: {anomaly['message']} "
                                    f"(Confidence: {anomaly.get('statistical_confidence', 'N/A')})"
                                )
                    except Exception as e:
                        ErrorHandler.handle_database_error(e, f"storing_alert_{symbol}")
                        continue
                        
            except Exception as e:
                ErrorHandler.handle_general_error(e, f"anomaly_detection_{symbol}")
                continue
        
        return anomalies_detected
    
    def _broadcast_update(self, current_prices: Dict[str, Dict], anomalies_count: int, sentiment: Dict):
        """Broadcast update to web application."""
        if not self.web_socket or not self.web_socket.connected:
            return
        
        try:
            # Format prices for web
            formatted_prices = []
            for symbol, data in current_prices.items():
                formatted_prices.append({
                    'symbol': symbol,
                    'name': data.get('name', symbol),
                    'price': float(data.get('price', 0)),
                    'price_change_percentage_24h': float(data.get('price_change_percentage_24h', 0)),
                    'timestamp': datetime.now().isoformat()
                })
            
            # Get recent alerts
            recent_alerts = self.db_ops.get_recent_alerts(hours=1)
            formatted_alerts = []
            for alert in recent_alerts:
                formatted_alerts.append({
                    'symbol': alert['symbol'],
                    'alert_type': alert['alert_type'],
                    'severity': alert['severity'],
                    'message': alert['message'],
                    'created_at': alert['created_at'].isoformat()
                })
            
            # Broadcast data
            broadcast_data = {
                'prices': formatted_prices,
                'alerts': formatted_alerts,
                'sentiment': sentiment,
                'anomalies_count': anomalies_count,
                'timestamp': datetime.now().isoformat()
            }
            
            self.broadcast_to_web(broadcast_data)
            
        except Exception as e:
            self.logger.error(f"Error broadcasting update: {e}")
    
    def cleanup_old_data(self, days: int = 30) -> int:
        """Clean up old price history data."""
        try:
            deleted_count = self.db_ops.cleanup_old_data(days)
            self.logger.info(f"Cleaned up {deleted_count} old price records")
            return deleted_count
        except Exception as e:
            ErrorHandler.handle_database_error(e, "data_cleanup")
            return 0
    
    def get_recent_alerts(self, hours: int = 24) -> List[Dict]:
        """Get recent alerts for monitoring purposes."""
        try:
            return self.db_ops.get_recent_alerts(hours)
        except Exception as e:
            ErrorHandler.handle_database_error(e, "fetching_recent_alerts")
            return []


def main():
    """Main entry point for the enhanced cryptocurrency monitoring script."""
    parser = argparse.ArgumentParser(description='Enhanced Cryptocurrency Price Monitoring System with Web Integration')
    parser.add_argument('--mock', action='store_true', 
                       help='Use mock data instead of real API calls (for testing)')
    parser.add_argument('--verbose', action='store_true', 
                       help='Enable verbose logging')
    parser.add_argument('--cleanup', action='store_true', 
                       help='Clean up old data and exit')
    parser.add_argument('--alerts', action='store_true', 
                       help='Show recent alerts and exit')
    parser.add_argument('--web-port', type=int, default=5000,
                       help='Web application port (default: 5000)')
    
    args = parser.parse_args()
    
    # Load configuration
    config = Config()
    
    # Initialize monitor
    monitor = CryptoMonitorWithWeb(config, use_mock=args.mock, verbose=args.verbose, web_port=args.web_port)
    
    try:
        if args.cleanup:
            # Cleanup mode
            deleted_count = monitor.cleanup_old_data()
            print(f"Cleaned up {deleted_count} old records")
            return 0
        
        elif args.alerts:
            # Show recent alerts
            alerts = monitor.get_recent_alerts()
            if alerts:
                print(f"\nRecent alerts ({len(alerts)} found):")
                print("-" * 80)
                for alert in alerts:
                    print(f"{alert['created_at']} - {alert['symbol']}: {alert['message']}")
            else:
                print("No recent alerts found")
            return 0
        
        else:
            # Normal monitoring mode
            success = monitor.run_monitoring_cycle()
            return 0 if success else 1
    
    except KeyboardInterrupt:
        print("\nMonitoring interrupted by user")
        return 0
    except Exception as e:
        print(f"Fatal error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

