"""Database logging for automation runs using SQLite."""
import sqlite3
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import json

# Standard logging configuration
logger = logging.getLogger("winAutoKit")
logger.setLevel(logging.DEBUG)


class AutomationLogger:
    """SQLite-based logger for automation runs."""

    DB_FILE = "automation_logs.db"
    TABLE_NAME = "runs"

    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the AutomationLogger.

        Args:
            db_path: Optional path to the database file. Defaults to automation_logs.db in current directory
        """
        self.db_path = db_path or self.DB_FILE
        self._initialize_database()

    def _initialize_database(self) -> None:
        """Create the database and table if they don't exist."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Create runs table
                cursor.execute(
                    f"""
                    CREATE TABLE IF NOT EXISTS {self.TABLE_NAME} (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        bot_name TEXT NOT NULL,
                        status TEXT NOT NULL,
                        message TEXT,
                        result TEXT,
                        timestamp TEXT NOT NULL
                    )
                    """
                )

                # Create index on bot_name for faster filtering
                cursor.execute(
                    f"""
                    CREATE INDEX IF NOT EXISTS idx_bot_name 
                    ON {self.TABLE_NAME} (bot_name)
                    """
                )

                conn.commit()
                logger.info(f"Database initialized at {self.db_path}")

        except sqlite3.Error as e:
            logger.error(f"Database initialization error: {e}")
            raise

    def log(
        self,
        bot_name: str,
        status: str,
        message: Optional[str] = None,
        result: Optional[str] = None,
        timestamp: Optional[str] = None,
    ) -> bool:
        """
        Insert a new run record into the database.

        Args:
            bot_name: Name of the bot (e.g., 'notepad_bot', 'calculator_bot')
            status: Status of the run ('success' or 'failure')
            message: Optional descriptive message
            result: Optional result data (can be serialized JSON or plain text)
            timestamp: Optional ISO format timestamp (defaults to current time)

        Returns:
            True if logging was successful, False otherwise
        """
        try:
            if timestamp is None:
                timestamp = datetime.now().isoformat()

            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                cursor.execute(
                    f"""
                    INSERT INTO {self.TABLE_NAME} 
                    (bot_name, status, message, result, timestamp)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (bot_name, status, message, result, timestamp),
                )

                conn.commit()
                logger.info(
                    f"Logged run: bot={bot_name}, status={status}, timestamp={timestamp}"
                )
                return True

        except sqlite3.Error as e:
            logger.error(f"Error logging run: {e}")
            return False

    def get_logs(self, limit: Optional[int] = None) -> List[Dict]:
        """
        Fetch all logs from the database as a list of dictionaries.

        Args:
            limit: Optional maximum number of records to return (default: all)

        Returns:
            List of dictionaries with keys: id, bot_name, status, message, result, timestamp
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row  # Return results as Row objects
                cursor = conn.cursor()

                query = f"SELECT * FROM {self.TABLE_NAME} ORDER BY id DESC"
                if limit:
                    query += f" LIMIT {limit}"

                cursor.execute(query)
                rows = cursor.fetchall()

                # Convert Row objects to dictionaries
                logs = [dict(row) for row in rows]
                logger.info(f"Retrieved {len(logs)} logs from database")
                return logs

        except sqlite3.Error as e:
            logger.error(f"Error retrieving logs: {e}")
            return []

    def get_logs_by_bot(self, bot_name: str, limit: Optional[int] = None) -> List[Dict]:
        """
        Fetch logs filtered by bot name.

        Args:
            bot_name: Name of the bot to filter by
            limit: Optional maximum number of records to return (default: all)

        Returns:
            List of dictionaries for the specified bot
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()

                query = f"SELECT * FROM {self.TABLE_NAME} WHERE bot_name = ? ORDER BY id DESC"
                if limit:
                    query += f" LIMIT {limit}"

                cursor.execute(query, (bot_name,))
                rows = cursor.fetchall()

                # Convert Row objects to dictionaries
                logs = [dict(row) for row in rows]
                logger.info(
                    f"Retrieved {len(logs)} logs for bot '{bot_name}' from database"
                )
                return logs

        except sqlite3.Error as e:
            logger.error(f"Error retrieving logs for bot '{bot_name}': {e}")
            return []

    def delete_logs_by_bot(self, bot_name: str) -> bool:
        """
        Delete all logs for a specific bot.

        Args:
            bot_name: Name of the bot whose logs should be deleted

        Returns:
            True if deletion was successful, False otherwise
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(f"DELETE FROM {self.TABLE_NAME} WHERE bot_name = ?", (bot_name,))
                conn.commit()
                deleted_count = cursor.rowcount
                logger.info(f"Deleted {deleted_count} logs for bot '{bot_name}'")
                return True

        except sqlite3.Error as e:
            logger.error(f"Error deleting logs for bot '{bot_name}': {e}")
            return False

    def clear_all_logs(self) -> bool:
        """
        Delete all logs from the database.

        Returns:
            True if deletion was successful, False otherwise
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(f"DELETE FROM {self.TABLE_NAME}")
                conn.commit()
                deleted_count = cursor.rowcount
                logger.info(f"Cleared all {deleted_count} logs from database")
                return True

        except sqlite3.Error as e:
            logger.error(f"Error clearing logs: {e}")
            return False

    def get_stats(self) -> Dict:
        """
        Get summary statistics about the logs.

        Returns:
            Dictionary with keys: total_runs, successful_runs, failed_runs, bots
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Total runs
                cursor.execute(f"SELECT COUNT(*) FROM {self.TABLE_NAME}")
                total_runs = cursor.fetchone()[0]

                # Successful runs
                cursor.execute(
                    f"SELECT COUNT(*) FROM {self.TABLE_NAME} WHERE status = 'success'"
                )
                successful_runs = cursor.fetchone()[0]

                # Failed runs
                cursor.execute(
                    f"SELECT COUNT(*) FROM {self.TABLE_NAME} WHERE status = 'failure'"
                )
                failed_runs = cursor.fetchone()[0]

                # Unique bots
                cursor.execute(f"SELECT DISTINCT bot_name FROM {self.TABLE_NAME}")
                bots = [row[0] for row in cursor.fetchall()]

                stats = {
                    "total_runs": total_runs,
                    "successful_runs": successful_runs,
                    "failed_runs": failed_runs,
                    "bots": bots,
                }
                logger.info(f"Retrieved database statistics: {stats}")
                return stats

        except sqlite3.Error as e:
            logger.error(f"Error retrieving statistics: {e}")
            return {}
