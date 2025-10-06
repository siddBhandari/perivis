#!/usr/bin/env python3
"""
Flask Web Application for Cryptocurrency Monitoring Dashboard
Provides real-time visualization of cryptocurrency prices and alerts.
"""

from flask import Flask, render_template, jsonify, request
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List

from config import Config
from database.operations import CryptoDatabaseOperations
from services.anomaly_detector import AnomalyDetector
from utils.logger import CryptoLogger

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'crypto_monitor_secret_key_2024'

# Try to import SocketIO, fallback to polling if not available
try:
    from flask_socketio import SocketIO, emit
    SOCKETIO_AVAILABLE = True
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
except Exception as e:
    print(f"WebSocket not available, using polling mode: {e}")
    SOCKETIO_AVAILABLE = False
    socketio = None

# Initialize components
config = Config()
logger_setup = CryptoLogger('INFO')
logger = logger_setup.get_logger(__name__)
db_ops = CryptoDatabaseOperations(config)
anomaly_detector = AnomalyDetector(config)

@app.route('/')
def dashboard():
    """Main dashboard page."""
    return render_template('dashboard.html')

@app.route('/api/cryptocurrencies')
def get_cryptocurrencies():
    """Get list of all cryptocurrencies."""
    try:
        cryptos = db_ops.get_all_cryptocurrencies()
        return jsonify({
            'success': True,
            'data': cryptos
        })
    except Exception as e:
        logger.error(f"Error fetching cryptocurrencies: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/latest-prices')
def get_latest_prices():
    """Get latest prices for all cryptocurrencies."""
    try:
        cryptos = db_ops.get_all_cryptocurrencies()
        latest_prices = []
        
        for crypto in cryptos:
            latest = db_ops.get_latest_price(crypto['symbol'])
            if latest:
                latest_prices.append({
                    'symbol': crypto['symbol'],
                    'name': crypto['name'],
                    'price': float(latest['price_usd']),
                    'price_change_24h': float(latest['price_change_24h']) if latest['price_change_24h'] else 0,
                    'price_change_percentage_24h': float(latest['price_change_percentage_24h']) if latest['price_change_percentage_24h'] else 0,
                    'volume_24h': float(latest['volume_24h']) if latest['volume_24h'] else 0,
                    'market_cap': float(latest['market_cap']) if latest['market_cap'] else 0,
                    'timestamp': latest['timestamp'].isoformat()
                })
        
        return jsonify({
            'success': True,
            'data': latest_prices,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Error fetching latest prices: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/alerts')
def get_alerts():
    """Get recent alerts."""
    try:
        hours = request.args.get('hours', 24, type=int)
        alerts = db_ops.get_recent_alerts(hours=hours)
        
        # Format alerts for frontend
        formatted_alerts = []
        for alert in alerts:
            formatted_alerts.append({
                'id': alert['id'],
                'symbol': alert['symbol'],
                'name': alert['name'],
                'alert_type': alert['alert_type'],
                'severity': alert['severity'],
                'message': alert['message'],
                'change_percentage': float(alert['change_percentage']) if alert['change_percentage'] else None,
                'volume_change_percentage': float(alert['volume_change_percentage']) if alert['volume_change_percentage'] else None,
                'created_at': alert['created_at'].isoformat(),
                'is_processed': alert['is_processed']
            })
        
        return jsonify({
            'success': True,
            'data': formatted_alerts,
            'count': len(formatted_alerts)
        })
    except Exception as e:
        logger.error(f"Error fetching alerts: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/price-history/<symbol>')
def get_price_history(symbol):
    """Get price history for a specific cryptocurrency."""
    try:
        hours = request.args.get('hours', 24, type=int)
        history = db_ops.get_price_history(symbol, hours=hours)
        
        formatted_history = []
        for record in history:
            formatted_history.append({
                'timestamp': record['timestamp'].isoformat(),
                'price': float(record['price_usd']),
                'volume_24h': float(record['volume_24h']) if record['volume_24h'] else 0,
                'price_change_percentage_24h': float(record['price_change_percentage_24h']) if record['price_change_percentage_24h'] else 0
            })
        
        return jsonify({
            'success': True,
            'data': formatted_history,
            'symbol': symbol
        })
    except Exception as e:
        logger.error(f"Error fetching price history for {symbol}: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/market-sentiment')
def get_market_sentiment():
    """Get current market sentiment analysis."""
    try:
        # Get latest prices for sentiment analysis
        cryptos = db_ops.get_all_cryptocurrencies()
        current_prices = {}
        
        for crypto in cryptos:
            latest = db_ops.get_latest_price(crypto['symbol'])
            if latest:
                current_prices[crypto['symbol']] = {
                    'price': float(latest['price_usd']),
                    'price_change_percentage_24h': float(latest['price_change_percentage_24h']) if latest['price_change_percentage_24h'] else 0
                }
        
        sentiment = anomaly_detector.analyze_market_sentiment(current_prices)
        
        return jsonify({
            'success': True,
            'data': sentiment,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Error analyzing market sentiment: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# WebSocket handlers (only if SocketIO is available)
if SOCKETIO_AVAILABLE:
    @socketio.on('connect')
    def handle_connect():
        """Handle client connection."""
        logger.info('Client connected to WebSocket')
        emit('status', {'message': 'Connected to crypto monitor'})

    @socketio.on('disconnect')
    def handle_disconnect():
        """Handle client disconnection."""
        logger.info('Client disconnected from WebSocket')

    @socketio.on('request_update')
    def handle_update_request():
        """Handle real-time update request."""
        try:
            # Get latest data
            cryptos = db_ops.get_all_cryptocurrencies()
            latest_prices = []
            
            for crypto in cryptos:
                latest = db_ops.get_latest_price(crypto['symbol'])
                if latest:
                    latest_prices.append({
                        'symbol': crypto['symbol'],
                        'name': crypto['name'],
                        'price': float(latest['price_usd']),
                        'price_change_percentage_24h': float(latest['price_change_percentage_24h']) if latest['price_change_percentage_24h'] else 0,
                        'timestamp': latest['timestamp'].isoformat()
                    })
            
            # Get recent alerts
            alerts = db_ops.get_recent_alerts(hours=1)  # Last hour
            formatted_alerts = []
            for alert in alerts:
                formatted_alerts.append({
                    'symbol': alert['symbol'],
                    'alert_type': alert['alert_type'],
                    'severity': alert['severity'],
                    'message': alert['message'],
                    'created_at': alert['created_at'].isoformat()
                })
            
            # Emit update
            emit('price_update', {
                'prices': latest_prices,
                'alerts': formatted_alerts,
                'timestamp': datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Error in real-time update: {e}")
            emit('error', {'message': str(e)})

def broadcast_price_update():
    """Broadcast price updates to all connected clients."""
    if not SOCKETIO_AVAILABLE:
        return
        
    try:
        # This would be called by the monitoring system when new data arrives
        cryptos = db_ops.get_all_cryptocurrencies()
        latest_prices = []
        
        for crypto in cryptos:
            latest = db_ops.get_latest_price(crypto['symbol'])
            if latest:
                latest_prices.append({
                    'symbol': crypto['symbol'],
                    'name': crypto['name'],
                    'price': float(latest['price_usd']),
                    'price_change_percentage_24h': float(latest['price_change_percentage_24h']) if latest['price_change_percentage_24h'] else 0,
                    'timestamp': latest['timestamp'].isoformat()
                })
        
        socketio.emit('price_update', {
            'prices': latest_prices,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error broadcasting price update: {e}")

if __name__ == '__main__':
    logger.info("Starting Flask web application...")
    if SOCKETIO_AVAILABLE:
        socketio.run(app, host='0.0.0.0', port=5000, debug=True)
    else:
        app.run(host='0.0.0.0', port=5000, debug=True)
