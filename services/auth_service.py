import psycopg2
import os
from typing import Optional, Dict
from datetime import datetime
import logging
from passlib.context import CryptContext

logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthService:
    """Authentication service for user management"""
    
    def __init__(self):
        self.db_url = os.getenv('DATABASE_URL')
        self._init_database()
    
    def _get_connection(self):
        """Get database connection"""
        return psycopg2.connect(self.db_url)
    
    def _init_database(self):
        """Initialize database tables"""
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            
            # Create users table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    password_hash VARCHAR(64) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP
                )
            """)
            
            # Create user_workers table (links users to their workers)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS user_workers (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    worker_id VARCHAR(50) NOT NULL,
                    worker_name VARCHAR(100),
                    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id, worker_id)
                )
            """)
            
            # Create user_stats table (aggregated user statistics)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS user_stats (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    total_ranges_completed INTEGER DEFAULT 0,
                    total_keys_checked BIGINT DEFAULT 0,
                    contribution_score INTEGER DEFAULT 0,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id)
                )
            """)
            
            conn.commit()
            cur.close()
            conn.close()
            
        except Exception as e:
            logger.error(f"Database initialization error: {str(e)}")
    
    def _hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        return pwd_context.hash(password)
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against bcrypt hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def register_user(self, username: str, email: str, password: str) -> tuple[bool, str]:
        """Register a new user"""
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            
            password_hash = self._hash_password(password)
            
            cur.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s) RETURNING id",
                (username, email, password_hash)
            )
            
            result = cur.fetchone()
            if not result:
                raise Exception("Failed to create user")
            
            user_id = result[0]
            
            # Initialize user stats
            cur.execute(
                "INSERT INTO user_stats (user_id) VALUES (%s)",
                (user_id,)
            )
            
            conn.commit()
            cur.close()
            conn.close()
            
            return True, "Registration successful!"
            
        except psycopg2.IntegrityError as e:
            if 'username' in str(e):
                return False, "Username already exists"
            elif 'email' in str(e):
                return False, "Email already registered"
            else:
                return False, "Registration failed"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def login_user(self, username: str, password: str) -> tuple[bool, Optional[Dict]]:
        """Login user and return user data"""
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            
            cur.execute(
                "SELECT id, username, email, password_hash FROM users WHERE username = %s",
                (username,)
            )
            
            result = cur.fetchone()
            
            if not result:
                cur.close()
                conn.close()
                return False, None
            
            user_id, username, email, password_hash = result
            
            if not self._verify_password(password, password_hash):
                cur.close()
                conn.close()
                return False, None
            
            user = (user_id, username, email)
            
            if user:
                user_id, username, email = user
                
                # Update last login
                cur.execute(
                    "UPDATE users SET last_login = %s WHERE id = %s",
                    (datetime.now(), user_id)
                )
                conn.commit()
                
                user_data = {
                    'id': user_id,
                    'username': username,
                    'email': email
                }
                
                cur.close()
                conn.close()
                
                return True, user_data
            else:
                cur.close()
                conn.close()
                return False, None
                
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            return False, None
    
    def add_worker_to_user(self, user_id: int, worker_id: str, worker_name: str) -> bool:
        """Link a worker to a user account"""
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            
            cur.execute(
                "INSERT INTO user_workers (user_id, worker_id, worker_name) VALUES (%s, %s, %s)",
                (user_id, worker_id, worker_name)
            )
            
            conn.commit()
            cur.close()
            conn.close()
            
            return True
            
        except psycopg2.IntegrityError:
            return False  # Worker already added
        except Exception as e:
            logger.error(f"Error adding worker: {str(e)}")
            return False
    
    def get_user_workers(self, user_id: int) -> list:
        """Get all workers for a user"""
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            
            cur.execute(
                "SELECT worker_id, worker_name, added_at FROM user_workers WHERE user_id = %s",
                (user_id,)
            )
            
            workers = [
                {
                    'worker_id': row[0],
                    'worker_name': row[1],
                    'added_at': row[2]
                }
                for row in cur.fetchall()
            ]
            
            cur.close()
            conn.close()
            
            return workers
            
        except Exception as e:
            logger.error(f"Error fetching workers: {str(e)}")
            return []
    
    def update_user_stats(self, user_id: int, ranges_completed: int, keys_checked: int, contribution: int):
        """Update user statistics"""
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            
            cur.execute(
                """UPDATE user_stats 
                   SET total_ranges_completed = total_ranges_completed + %s,
                       total_keys_checked = total_keys_checked + %s,
                       contribution_score = contribution_score + %s,
                       updated_at = %s
                   WHERE user_id = %s""",
                (ranges_completed, keys_checked, contribution, datetime.now(), user_id)
            )
            
            conn.commit()
            cur.close()
            conn.close()
            
        except Exception as e:
            logger.error(f"Error updating stats: {str(e)}")
    
    def get_user_stats(self, user_id: int) -> Optional[Dict]:
        """Get user statistics"""
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            
            cur.execute(
                "SELECT total_ranges_completed, total_keys_checked, contribution_score FROM user_stats WHERE user_id = %s",
                (user_id,)
            )
            
            result = cur.fetchone()
            
            cur.close()
            conn.close()
            
            if result:
                return {
                    'total_ranges_completed': result[0],
                    'total_keys_checked': result[1],
                    'contribution_score': result[2]
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error fetching stats: {str(e)}")
            return None
    
    def remove_worker_from_user(self, user_id: int, worker_id: str) -> bool:
        """Remove a worker from user account"""
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            
            cur.execute(
                "DELETE FROM user_workers WHERE user_id = %s AND worker_id = %s",
                (user_id, worker_id)
            )
            
            conn.commit()
            cur.close()
            conn.close()
            
            return True
            
        except Exception as e:
            logger.error(f"Error removing worker: {str(e)}")
            return False
