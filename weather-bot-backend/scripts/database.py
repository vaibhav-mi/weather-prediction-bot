"""
Database Models and Operations
Handles all database interactions for the weather bot
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import json
import logging
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.config import DATABASE_CONFIG

logger = logging.getLogger(__name__)


class WeatherDatabase:
    """Manages database operations for weather predictions"""
    
    def __init__(self, db_path: Path = None):
        """
        Initialize database connection
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path or DATABASE_CONFIG['sqlite_path']
        self.conn = None
        self.cursor = None
        self._connect()
        self._create_tables()
    
    def _connect(self):
        """Establish database connection"""
        try:
            self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
            self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
            self.cursor = self.conn.cursor()
            logger.info(f"Connected to database: {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Database connection error: {e}")
            raise
    
    def _create_tables(self):
        """Create database tables if they don't exist"""
        try:
            # Predictions table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    image_path TEXT NOT NULL,
                    predicted_weather TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    all_predictions TEXT,
                    location TEXT,
                    model_version TEXT,
                    processing_time REAL
                )
            ''')
            
            # Scraping logs table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS scraping_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    source_name TEXT NOT NULL,
                    source_url TEXT NOT NULL,
                    status TEXT NOT NULL,
                    error_message TEXT,
                    image_path TEXT
                )
            ''')
            
            # Model training history table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS training_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    model_name TEXT NOT NULL,
                    epochs INTEGER,
                    final_accuracy REAL,
                    final_loss REAL,
                    training_time REAL,
                    model_path TEXT,
                    notes TEXT
                )
            ''')
            
            # System logs table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    level TEXT NOT NULL,
                    component TEXT NOT NULL,
                    message TEXT NOT NULL,
                    details TEXT
                )
            ''')
            
            self.conn.commit()
            logger.info("Database tables created/verified")
            
        except sqlite3.Error as e:
            logger.error(f"Error creating tables: {e}")
            raise
    
    def insert_prediction(self, 
                         image_path: str,
                         predicted_weather: str,
                         confidence: float,
                         all_predictions: Dict[str, float],
                         location: str = None,
                         model_version: str = None,
                         processing_time: float = None) -> int:
        """
        Insert a new prediction record
        
        Args:
            image_path: Path to the analyzed image
            predicted_weather: Predicted weather category
            confidence: Confidence score (0-1)
            all_predictions: Dictionary of all category predictions
            location: Location name (optional)
            model_version: Model version used (optional)
            processing_time: Processing time in seconds (optional)
            
        Returns:
            ID of inserted record
        """
        try:
            self.cursor.execute('''
                INSERT INTO predictions 
                (image_path, predicted_weather, confidence, all_predictions, 
                 location, model_version, processing_time)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                image_path,
                predicted_weather,
                confidence,
                json.dumps(all_predictions),
                location,
                model_version,
                processing_time
            ))
            
            self.conn.commit()
            record_id = self.cursor.lastrowid
            logger.info(f"Prediction inserted: ID={record_id}, weather={predicted_weather}, confidence={confidence:.2%}")
            
            return record_id
            
        except sqlite3.Error as e:
            logger.error(f"Error inserting prediction: {e}")
            raise
    
    def get_predictions(self, 
                       limit: int = 100,
                       location: str = None,
                       start_date: datetime = None,
                       end_date: datetime = None) -> List[Dict]:
        """
        Retrieve predictions from database
        
        Args:
            limit: Maximum number of records to return
            location: Filter by location
            start_date: Filter by start date
            end_date: Filter by end date
            
        Returns:
            List of prediction records
        """
        try:
            query = "SELECT * FROM predictions WHERE 1=1"
            params = []
            
            if location:
                query += " AND location = ?"
                params.append(location)
            
            if start_date:
                query += " AND timestamp >= ?"
                params.append(start_date.isoformat())
            
            if end_date:
                query += " AND timestamp <= ?"
                params.append(end_date.isoformat())
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            self.cursor.execute(query, params)
            rows = self.cursor.fetchall()
            
            predictions = []
            for row in rows:
                pred = dict(row)
                # Parse JSON fields
                if pred['all_predictions']:
                    pred['all_predictions'] = json.loads(pred['all_predictions'])
                predictions.append(pred)
            
            return predictions
            
        except sqlite3.Error as e:
            logger.error(f"Error retrieving predictions: {e}")
            raise
    
    def get_latest_prediction(self, location: str = None) -> Optional[Dict]:
        """
        Get the most recent prediction
        
        Args:
            location: Filter by location (optional)
            
        Returns:
            Latest prediction record or None
        """
        predictions = self.get_predictions(limit=1, location=location)
        return predictions[0] if predictions else None
    
    def get_prediction_stats(self, days: int = 7) -> Dict:
        """
        Get statistics about predictions
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dictionary with statistics
        """
        try:
            # Get date range
            self.cursor.execute('''
                SELECT 
                    COUNT(*) as total_predictions,
                    predicted_weather,
                    COUNT(*) as count,
                    AVG(confidence) as avg_confidence
                FROM predictions
                WHERE timestamp >= datetime('now', '-' || ? || ' days')
                GROUP BY predicted_weather
            ''', (days,))
            
            rows = self.cursor.fetchall()
            
            stats = {
                'total_predictions': sum(row['count'] for row in rows),
                'by_weather': {}
            }
            
            for row in rows:
                stats['by_weather'][row['predicted_weather']] = {
                    'count': row['count'],
                    'avg_confidence': row['avg_confidence']
                }
            
            return stats
            
        except sqlite3.Error as e:
            logger.error(f"Error getting statistics: {e}")
            raise
    
    def insert_scraping_log(self,
                           source_name: str,
                           source_url: str,
                           status: str,
                           error_message: str = None,
                           image_path: str = None) -> int:
        """
        Log a scraping attempt
        
        Args:
            source_name: Name of the source
            source_url: URL of the source
            status: Status ('success', 'failed')
            error_message: Error message if failed
            image_path: Path to downloaded image
            
        Returns:
            ID of inserted record
        """
        try:
            self.cursor.execute('''
                INSERT INTO scraping_logs 
                (source_name, source_url, status, error_message, image_path)
                VALUES (?, ?, ?, ?, ?)
            ''', (source_name, source_url, status, error_message, image_path))
            
            self.conn.commit()
            return self.cursor.lastrowid
            
        except sqlite3.Error as e:
            logger.error(f"Error inserting scraping log: {e}")
            raise
    
    def insert_training_log(self,
                           model_name: str,
                           epochs: int,
                           final_accuracy: float,
                           final_loss: float,
                           training_time: float,
                           model_path: str,
                           notes: str = None) -> int:
        """
        Log a model training session
        
        Args:
            model_name: Name of the model
            epochs: Number of epochs trained
            final_accuracy: Final validation accuracy
            final_loss: Final validation loss
            training_time: Training time in seconds
            model_path: Path to saved model
            notes: Additional notes
            
        Returns:
            ID of inserted record
        """
        try:
            self.cursor.execute('''
                INSERT INTO training_history
                (model_name, epochs, final_accuracy, final_loss, 
                 training_time, model_path, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (model_name, epochs, final_accuracy, final_loss,
                  training_time, model_path, notes))
            
            self.conn.commit()
            return self.cursor.lastrowid
            
        except sqlite3.Error as e:
            logger.error(f"Error inserting training log: {e}")
            raise
    
    def insert_system_log(self,
                         level: str,
                         component: str,
                         message: str,
                         details: Dict = None) -> int:
        """
        Insert a system log entry
        
        Args:
            level: Log level ('INFO', 'WARNING', 'ERROR')
            component: Component name
            message: Log message
            details: Additional details as dictionary
            
        Returns:
            ID of inserted record
        """
        try:
            self.cursor.execute('''
                INSERT INTO system_logs
                (level, component, message, details)
                VALUES (?, ?, ?, ?)
            ''', (level, component, message, json.dumps(details) if details else None))
            
            self.conn.commit()
            return self.cursor.lastrowid
            
        except sqlite3.Error as e:
            logger.error(f"Error inserting system log: {e}")
            raise
    
    def get_system_health(self) -> Dict:
        """
        Get system health metrics
        
        Returns:
            Dictionary with health metrics
        """
        try:
            # Get recent predictions count
            self.cursor.execute('''
                SELECT COUNT(*) as count 
                FROM predictions 
                WHERE timestamp >= datetime('now', '-1 hour')
            ''')
            recent_predictions = self.cursor.fetchone()['count']
            
            # Get recent errors
            self.cursor.execute('''
                SELECT COUNT(*) as count 
                FROM system_logs 
                WHERE level = 'ERROR' 
                AND timestamp >= datetime('now', '-1 hour')
            ''')
            recent_errors = self.cursor.fetchone()['count']
            
            # Get scraping success rate
            self.cursor.execute('''
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) as successful
                FROM scraping_logs 
                WHERE timestamp >= datetime('now', '-24 hours')
            ''')
            scraping = self.cursor.fetchone()
            
            scraping_success_rate = 0
            if scraping['total'] > 0:
                scraping_success_rate = scraping['successful'] / scraping['total']
            
            return {
                'status': 'healthy' if recent_errors == 0 else 'degraded',
                'recent_predictions': recent_predictions,
                'recent_errors': recent_errors,
                'scraping_success_rate': scraping_success_rate,
                'timestamp': datetime.now().isoformat()
            }
            
        except sqlite3.Error as e:
            logger.error(f"Error getting system health: {e}")
            raise
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()


# Singleton instance
_db_instance = None

def get_database() -> WeatherDatabase:
    """Get or create database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = WeatherDatabase()
    return _db_instance


if __name__ == "__main__":
    # Test database operations
    with WeatherDatabase() as db:
        print("Database initialized successfully")
        
        # Test prediction insertion
        test_pred_id = db.insert_prediction(
            image_path="/test/image.jpg",
            predicted_weather="sunny",
            confidence=0.95,
            all_predictions={'sunny': 0.95, 'cloudy': 0.03, 'rainy': 0.02},
            location="TestCity"
        )
        print(f"Test prediction inserted: ID={test_pred_id}")
        
        # Get predictions
        predictions = db.get_predictions(limit=5)
        print(f"Retrieved {len(predictions)} predictions")
        
        # Get stats
        stats = db.get_prediction_stats(days=30)
        print(f"Stats: {stats}")
        
        # Get health
        health = db.get_system_health()
        print(f"Health: {health}")
