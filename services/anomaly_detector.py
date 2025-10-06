"""
Anomaly detection service for cryptocurrency price movements.
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime, timedelta
from config import Config

logger = logging.getLogger(__name__)

class AnomalyDetector:
    """Detects anomalous price movements in cryptocurrency data."""
    
    def __init__(self, config: Config):
        self.config = config
        self.price_threshold = config.PRICE_CHANGE_THRESHOLD
        self.volume_threshold = config.VOLUME_CHANGE_THRESHOLD
    
    def detect_anomalies(self, current_data: Dict, historical_data: List[Dict]) -> List[Dict]:
        """
        Detect anomalies in cryptocurrency price data.
        
        Args:
            current_data: Current price data for a cryptocurrency
            historical_data: Historical price data (last 24 hours)
            
        Returns:
            List of detected anomalies
        """
        anomalies = []
        
        if not current_data or not historical_data:
            return anomalies
        
        # Convert historical data to DataFrame for easier analysis
        df = pd.DataFrame(historical_data)
        if len(df) < 2:
            return anomalies
        
        # Sort by timestamp
        df = df.sort_values('timestamp')
        
        # Detect price anomalies
        price_anomalies = self._detect_price_anomalies(current_data, df)
        anomalies.extend(price_anomalies)
        
        # Detect volume anomalies
        volume_anomalies = self._detect_volume_anomalies(current_data, df)
        anomalies.extend(volume_anomalies)
        
        # Detect statistical anomalies
        statistical_anomalies = self._detect_statistical_anomalies(current_data, df)
        anomalies.extend(statistical_anomalies)
        
        return anomalies
    
    def _detect_price_anomalies(self, current_data: Dict, df: pd.DataFrame) -> List[Dict]:
        """Detect price movement anomalies."""
        anomalies = []
        current_price = current_data.get('price')
        
        if not current_price:
            return anomalies
        
        # Calculate recent price statistics
        recent_prices = df['price_usd'].tail(10)  # Last 10 data points
        if len(recent_prices) < 2:
            return anomalies
        
        # Convert to float to avoid decimal/float type issues
        recent_prices = recent_prices.astype(float)
        mean_price = recent_prices.mean()
        std_price = recent_prices.std()
        
        # Calculate price change percentage
        price_change_pct = ((current_price - mean_price) / mean_price) * 100
        
        # Check for significant price movements
        if abs(price_change_pct) > self.price_threshold:
            severity = self._calculate_severity(abs(price_change_pct))
            
            anomaly = {
                'alert_type': 'price_spike' if price_change_pct > 0 else 'price_drop',
                'previous_price': mean_price,
                'current_price': current_price,
                'change_percentage': price_change_pct,
                'volume_change_percentage': None,
                'message': f"Significant price {'increase' if price_change_pct > 0 else 'decrease'} of {price_change_pct:.2f}% detected",
                'severity': severity,
                'statistical_confidence': self._calculate_confidence(abs(price_change_pct), std_price, mean_price)
            }
            anomalies.append(anomaly)
        
        return anomalies
    
    def _detect_volume_anomalies(self, current_data: Dict, df: pd.DataFrame) -> List[Dict]:
        """Detect volume anomalies."""
        anomalies = []
        current_volume = current_data.get('volume_24h')
        
        if not current_volume:
            return anomalies
        
        # Calculate recent volume statistics
        recent_volumes = df['volume_24h'].dropna().tail(10)
        if len(recent_volumes) < 2:
            return anomalies
        
        # Convert to float to avoid decimal/float type issues
        recent_volumes = recent_volumes.astype(float)
        mean_volume = recent_volumes.mean()
        
        # Calculate volume change percentage
        volume_change_pct = ((current_volume - mean_volume) / mean_volume) * 100
        
        # Check for significant volume changes
        if abs(volume_change_pct) > self.volume_threshold:
            severity = self._calculate_severity(abs(volume_change_pct), volume_threshold=True)
            
            anomaly = {
                'alert_type': 'volume_spike',
                'previous_price': current_data.get('price'),
                'current_price': current_data.get('price'),
                'change_percentage': None,
                'volume_change_percentage': volume_change_pct,
                'message': f"Significant volume {'increase' if volume_change_pct > 0 else 'decrease'} of {volume_change_pct:.2f}% detected",
                'severity': severity,
                'statistical_confidence': self._calculate_volume_confidence(abs(volume_change_pct))
            }
            anomalies.append(anomaly)
        
        return anomalies
    
    def _detect_statistical_anomalies(self, current_data: Dict, df: pd.DataFrame) -> List[Dict]:
        """Detect statistical anomalies using Z-score analysis."""
        anomalies = []
        current_price = current_data.get('price')
        
        if not current_price or len(df) < 10:
            return anomalies
        
        # Calculate Z-score for current price
        prices = df['price_usd'].tail(20)  # Use last 20 data points
        # Convert to float to avoid decimal/float type issues
        prices = prices.astype(float)
        mean_price = prices.mean()
        std_price = prices.std()
        
        if std_price == 0:
            return anomalies
        
        z_score = abs((current_price - mean_price) / std_price)
        
        # Flag if Z-score is greater than 3 (statistical outlier)
        if z_score > 3:
            price_change_pct = ((current_price - mean_price) / mean_price) * 100
            
            anomaly = {
                'alert_type': 'statistical_outlier',
                'previous_price': mean_price,
                'current_price': current_price,
                'change_percentage': price_change_pct,
                'volume_change_percentage': None,
                'message': f"Statistical outlier detected: Z-score of {z_score:.2f} (price change: {price_change_pct:.2f}%)",
                'severity': 'high' if z_score > 4 else 'medium',
                'statistical_confidence': min(z_score / 5.0, 1.0)  # Normalize confidence
            }
            anomalies.append(anomaly)
        
        return anomalies
    
    def _calculate_severity(self, change_percentage: float, volume_threshold: bool = False) -> str:
        """Calculate alert severity based on change percentage."""
        if volume_threshold:
            # Volume thresholds are typically higher
            if change_percentage > 200:
                return 'critical'
            elif change_percentage > 100:
                return 'high'
            elif change_percentage > 50:
                return 'medium'
            else:
                return 'low'
        else:
            # Price thresholds
            if change_percentage > 25:
                return 'critical'
            elif change_percentage > 15:
                return 'high'
            elif change_percentage > 10:
                return 'medium'
            else:
                return 'low'
    
    def _calculate_confidence(self, change_percentage: float, std_dev: float, mean_price: float) -> float:
        """Calculate statistical confidence in the anomaly detection."""
        if std_dev == 0 or mean_price == 0:
            return 0.5
        
        # Higher confidence for larger deviations relative to standard deviation
        relative_deviation = change_percentage / ((std_dev / mean_price) * 100)
        confidence = min(relative_deviation / 3.0, 1.0)  # Normalize to 0-1
        return max(confidence, 0.1)  # Minimum confidence of 0.1
    
    def _calculate_volume_confidence(self, volume_change_percentage: float) -> float:
        """Calculate confidence for volume anomaly detection."""
        # Volume changes are more volatile, so adjust confidence accordingly
        confidence = min(volume_change_percentage / 100.0, 1.0)
        return max(confidence, 0.1)
    
    def analyze_market_sentiment(self, all_current_data: Dict[str, Dict]) -> Dict:
        """
        Analyze overall market sentiment based on all cryptocurrency data.
        
        Args:
            all_current_data: Dictionary of all current cryptocurrency data
            
        Returns:
            Market sentiment analysis
        """
        if not all_current_data:
            return {'sentiment': 'unknown', 'confidence': 0.0}
        
        positive_changes = 0
        negative_changes = 0
        total_volume_change = 0
        valid_data_points = 0
        
        for symbol, data in all_current_data.items():
            price_change = data.get('price_change_percentage_24h')
            if price_change is not None:
                if price_change > 0:
                    positive_changes += 1
                else:
                    negative_changes += 1
                valid_data_points += 1
        
        if valid_data_points == 0:
            return {'sentiment': 'unknown', 'confidence': 0.0}
        
        # Calculate sentiment
        positive_ratio = positive_changes / valid_data_points
        
        if positive_ratio > 0.6:
            sentiment = 'bullish'
        elif positive_ratio < 0.4:
            sentiment = 'bearish'
        else:
            sentiment = 'neutral'
        
        # Calculate confidence based on how clear the trend is
        confidence = abs(positive_ratio - 0.5) * 2
        
        return {
            'sentiment': sentiment,
            'confidence': confidence,
            'positive_changes': positive_changes,
            'negative_changes': negative_changes,
            'total_cryptocurrencies': valid_data_points
        }
