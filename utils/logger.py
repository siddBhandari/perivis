"""
Logging configuration for the cryptocurrency monitoring system.
"""
import logging
import logging.handlers
import os
from datetime import datetime
from typing import Optional

class CryptoLogger:
    """Centralized logging configuration for the crypto monitoring system."""
    
    def __init__(self, log_level: str = 'INFO', log_file: Optional[str] = None):
        self.log_level = getattr(logging, log_level.upper(), logging.INFO)
        self.log_file = log_file or f"crypto_monitor_{datetime.now().strftime('%Y%m%d')}.log"
        self._setup_logging()
    
    def _setup_logging(self) -> None:
        """Set up logging configuration."""
        # Create logs directory if it doesn't exist
        log_dir = "logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        log_path = os.path.join(log_dir, self.log_file)
        
        # Configure root logger
        logging.basicConfig(
            level=self.log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S',
            handlers=[
                # Console handler
                logging.StreamHandler(),
                # File handler with rotation
                logging.handlers.RotatingFileHandler(
                    log_path,
                    maxBytes=10*1024*1024,  # 10MB
                    backupCount=5
                )
            ]
        )
        
        # Set specific loggers to appropriate levels
        logging.getLogger('requests').setLevel(logging.WARNING)
        logging.getLogger('urllib3').setLevel(logging.WARNING)
        logging.getLogger('psycopg2').setLevel(logging.WARNING)
    
    @staticmethod
    def get_logger(name: str) -> logging.Logger:
        """Get a logger instance for a specific module."""
        return logging.getLogger(name)
    
    @staticmethod
    def log_anomaly(logger: logging.Logger, symbol: str, anomaly: dict) -> None:
        """Log an anomaly detection with structured information."""
        logger.warning(
            f"ANOMALY DETECTED - {symbol}: {anomaly['alert_type']} - "
            f"Severity: {anomaly['severity']} - {anomaly['message']}"
        )
    
    @staticmethod
    def log_price_update(logger: logging.Logger, symbol: str, price: float, change_pct: float) -> None:
        """Log a price update with change information."""
        logger.info(f"Price update - {symbol}: ${price:.2f} ({change_pct:+.2f}%)")
    
    @staticmethod
    def log_error_with_context(logger: logging.Logger, error: Exception, context: str) -> None:
        """Log an error with additional context information."""
        logger.error(f"Error in {context}: {str(error)}", exc_info=True)
    
    @staticmethod
    def log_performance_metrics(logger: logging.Logger, operation: str, duration: float, 
                              records_processed: int = 0) -> None:
        """Log performance metrics for operations."""
        if records_processed > 0:
            logger.info(f"Performance - {operation}: {duration:.2f}s ({records_processed} records)")
        else:
            logger.info(f"Performance - {operation}: {duration:.2f}s")


class ErrorHandler:
    """Centralized error handling for the crypto monitoring system."""
    
    @staticmethod
    def handle_api_error(error: Exception, context: str) -> bool:
        """
        Handle API-related errors.
        
        Returns:
            True if error was handled and operation should continue, False otherwise
        """
        logger = logging.getLogger(__name__)
        
        if isinstance(error, ConnectionError):
            logger.error(f"Connection error in {context}: {error}")
            return False
        elif isinstance(error, TimeoutError):
            logger.error(f"Timeout error in {context}: {error}")
            return False
        elif hasattr(error, 'response') and error.response.status_code == 429:
            logger.warning(f"Rate limit exceeded in {context}, will retry later")
            return False
        elif hasattr(error, 'response') and error.response.status_code >= 500:
            logger.error(f"Server error in {context}: {error}")
            return False
        else:
            logger.error(f"Unexpected API error in {context}: {error}")
            return False
    
    @staticmethod
    def handle_database_error(error: Exception, context: str) -> bool:
        """
        Handle database-related errors.
        
        Returns:
            True if error was handled and operation should continue, False otherwise
        """
        logger = logging.getLogger(__name__)
        
        if "connection" in str(error).lower():
            logger.error(f"Database connection error in {context}: {error}")
            return False
        elif "duplicate key" in str(error).lower():
            logger.warning(f"Duplicate key error in {context}: {error}")
            return True  # Continue operation, this is usually not critical
        elif "foreign key" in str(error).lower():
            logger.error(f"Foreign key constraint error in {context}: {error}")
            return False
        else:
            logger.error(f"Database error in {context}: {error}")
            return False
    
    @staticmethod
    def handle_general_error(error: Exception, context: str) -> bool:
        """
        Handle general errors.
        
        Returns:
            True if error was handled and operation should continue, False otherwise
        """
        logger = logging.getLogger(__name__)
        logger.error(f"Unexpected error in {context}: {error}", exc_info=True)
        return False
