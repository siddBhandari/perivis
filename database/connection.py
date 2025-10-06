"""
Database connection management for the cryptocurrency monitoring system.
"""
import psycopg2
import psycopg2.extras
from contextlib import contextmanager
from typing import Generator, Optional
import logging
from config import Config

logger = logging.getLogger(__name__)

class DatabaseConnection:
    """Handles database connections and operations."""
    
    def __init__(self, config: Config):
        self.config = config
        self._connection = None
    
    def connect(self) -> None:
        """Establish database connection."""
        try:
            self._connection = psycopg2.connect(
                host=self.config.DB_HOST,
                port=self.config.DB_PORT,
                database=self.config.DB_NAME,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD
            )
            logger.info("Database connection established successfully")
        except psycopg2.Error as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    def disconnect(self) -> None:
        """Close database connection."""
        if self._connection:
            self._connection.close()
            logger.info("Database connection closed")
    
    @contextmanager
    def get_cursor(self) -> Generator[psycopg2.extras.RealDictCursor, None, None]:
        """Context manager for database cursor."""
        if not self._connection or self._connection.closed:
            self.connect()
        
        cursor = self._connection.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        try:
            yield cursor
            self._connection.commit()
        except Exception as e:
            self._connection.rollback()
            logger.error(f"Database operation failed: {e}")
            raise
        finally:
            cursor.close()
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> list:
        """Execute a SELECT query and return results."""
        with self.get_cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()
    
    def execute_insert(self, query: str, params: Optional[tuple] = None) -> int:
        """Execute an INSERT query and return the inserted ID."""
        with self.get_cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchone()['id'] if cursor.description else None
    
    def execute_update(self, query: str, params: Optional[tuple] = None) -> int:
        """Execute an UPDATE query and return the number of affected rows."""
        with self.get_cursor() as cursor:
            cursor.execute(query, params)
            return cursor.rowcount
    
    def health_check(self) -> bool:
        """Check if database connection is healthy."""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("SELECT 1")
                return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False
