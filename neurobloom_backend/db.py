"""
Database Configuration and Models
MySQL database for Mental Wellness Platform
"""

import mysql.connector
from mysql.connector import Error, pooling
import os
from datetime import datetime
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

class DatabaseConfig:
    """MySQL Database Configuration"""
    
    # Database connection settings
    HOST = os.getenv('DB_HOST', 'localhost')
    PORT = os.getenv('DB_PORT', '3306')
    USER = os.getenv('DB_USER', 'root')
    PASSWORD = os.getenv('DB_PASSWORD', '')
    DATABASE = os.getenv('DB_NAME', 'neurobloom_db')
    
    # Connection pool settings
    POOL_NAME = 'neurobloom_pool'
    POOL_SIZE = 20

# ============================================================================
# DATABASE CONNECTION POOL
# ============================================================================

connection_pool = None

def initialize_pool():
    """Initialize MySQL connection pool"""
    global connection_pool
    
    try:
        connection_pool = pooling.MySQLConnectionPool(
            pool_name=DatabaseConfig.POOL_NAME,
            pool_size=DatabaseConfig.POOL_SIZE,
            pool_reset_session=True,
            host=DatabaseConfig.HOST,
            port=DatabaseConfig.PORT,
            user=DatabaseConfig.USER,
            password=DatabaseConfig.PASSWORD,
            database=DatabaseConfig.DATABASE
        )
        print("✓ MySQL connection pool initialized")
        return True
    except Error as e:
        print(f"⚠️  Error creating connection pool: {e}")
        return False

def get_connection():
    """Get connection from pool"""
    try:
        return connection_pool.get_connection()
    except Error as e:
        print(f"Error getting connection: {e}")
        return None

# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def create_database():
    """Create database if it doesn't exist"""
    try:
        connection = mysql.connector.connect(
            host=DatabaseConfig.HOST,
            port=DatabaseConfig.PORT,
            user=DatabaseConfig.USER,
            password=DatabaseConfig.PASSWORD
        )
        
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DatabaseConfig.DATABASE}")
        cursor.close()
        connection.close()
        
        print(f"✓ Database '{DatabaseConfig.DATABASE}' ready")
        return True
    
    except Error as e:
        print(f"⚠️  Error creating database: {e}")
        return False

def create_tables():
    """Create all required tables"""
    
    connection = None
    cursor = None
    
    try:
        connection = get_connection()
        if not connection:
            print("⚠️  Could not get database connection")
            return False
            
        cursor = connection.cursor()
        
        # Drop tables if they exist
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("DROP TABLE IF EXISTS emotion_tracking")
        cursor.execute("DROP TABLE IF EXISTS game_sessions")
        cursor.execute("DROP TABLE IF EXISTS emotion_summary")
        cursor.execute("DROP TABLE IF EXISTS psychological_assessments")
        cursor.execute("DROP TABLE IF EXISTS wellness_scores")
        cursor.execute("DROP TABLE IF EXISTS vr_sessions")
        cursor.execute("DROP TABLE IF EXISTS chat_messages")
        cursor.execute("DROP TABLE IF EXISTS emotion_sessions")
        cursor.execute("DROP TABLE IF EXISTS users")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        connection.commit()
        
        # Create users table first
        cursor.execute("""
            CREATE TABLE users (
                user_id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(100) UNIQUE NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        connection.commit()
        print(f"✓ Table 'users' ready")
        
        # Create emotion_sessions table  
        cursor.execute("""
            CREATE TABLE emotion_sessions (
                session_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NULL,
                emotion VARCHAR(50) NOT NULL,
                confidence FLOAT NOT NULL,
                all_emotions TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        connection.commit()
        print(f"✓ Table 'emotion_sessions' ready")
        
        # Create chat_messages table
        cursor.execute("""
            CREATE TABLE chat_messages (
                message_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NULL,
                user_message TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                api_used VARCHAR(50),
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        connection.commit()
        print(f"✓ Table 'chat_messages' ready")
        
        # Create vr_sessions table
        cursor.execute("""
            CREATE TABLE vr_sessions (
                vr_session_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NULL,
                game_id INT NOT NULL,
                game_name VARCHAR(255) NOT NULL,
                duration_minutes INT,
                completed BOOLEAN DEFAULT FALSE,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        connection.commit()
        print(f"✓ Table 'vr_sessions' ready")
        
        # Create wellness_scores table
        cursor.execute("""
            CREATE TABLE wellness_scores (
                score_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NULL,
                overall_score FLOAT,
                emotion_score FLOAT,
                chat_engagement_score FLOAT,
                vr_participation_score FLOAT,
                calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        connection.commit()
        print(f"✓ Table 'wellness_scores' ready")
        
        # Create psychological_assessments table
        cursor.execute("""
            CREATE TABLE psychological_assessments (
                assessment_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NULL,
                session_id VARCHAR(255),
                depression_score FLOAT,
                anxiety_score FLOAT,
                stress_score FLOAT,
                overall_wellbeing FLOAT,
                responses TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        connection.commit()
        print(f"✓ Table 'psychological_assessments' ready")
        
        # Create emotion_summary table for tracking entry/exit emotions
        cursor.execute("""
            CREATE TABLE emotion_summary (
                summary_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NULL,
                session_id VARCHAR(255),
                entry_emotion VARCHAR(50),
                entry_confidence FLOAT,
                entry_probabilities TEXT,
                exit_emotion VARCHAR(50),
                exit_confidence FLOAT,
                exit_probabilities TEXT,
                emotion_improvement FLOAT,
                session_duration_minutes INT,
                entry_time TIMESTAMP,
                exit_time TIMESTAMP NULL,
                INDEX idx_session (session_id),
                INDEX idx_user (user_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        connection.commit()
        print(f"✓ Table 'emotion_summary' ready")
        
        # Create game_sessions table for tracking game play time
        cursor.execute("""
            CREATE TABLE game_sessions (
                game_session_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NULL,
                session_id VARCHAR(255),
                game_name VARCHAR(255),
                game_url TEXT,
                start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                end_time TIMESTAMP NULL,
                duration_seconds INT,
                INDEX idx_session (session_id),
                INDEX idx_user (user_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        connection.commit()
        print(f"✓ Table 'game_sessions' ready")
        
        # Create emotion_tracking table for background emotion tracking
        cursor.execute("""
            CREATE TABLE emotion_tracking (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                session_id VARCHAR(255),
                emotion VARCHAR(50) NOT NULL,
                confidence FLOAT,
                page VARCHAR(255),
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_user_session (user_id, session_id),
                INDEX idx_timestamp (timestamp)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        connection.commit()
        print(f"✓ Table 'emotion_tracking' ready")
        
        return True
    
    except Error as e:
        print(f"⚠️  Error creating tables: {e}")
        if connection:
            connection.rollback()
        return False
    
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

def initialize_database():
    """Initialize complete database setup"""
    print("\n🔄 Initializing database...")
    
    # Create database
    if not create_database():
        return False
    
    # Initialize connection pool
    if not initialize_pool():
        return False
    
    # Create tables
    if not create_tables():
        return False
    
    print("✓ Database initialization complete\n")
    return True

# ============================================================================
# USER OPERATIONS
# ============================================================================

def create_user(username, email):
    """Create a new user"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        query = "INSERT INTO users (username, email) VALUES (%s, %s)"
        cursor.execute(query, (username, email))
        connection.commit()
        
        user_id = cursor.lastrowid
        cursor.close()
        connection.close()
        
        return user_id
    
    except Error as e:
        print(f"Error creating user: {e}")
        return None

def get_user(user_id=None, username=None, email=None):
    """Get user by ID, username, or email"""
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        
        if user_id:
            query = "SELECT * FROM users WHERE user_id = %s"
            cursor.execute(query, (user_id,))
        elif username:
            query = "SELECT * FROM users WHERE username = %s"
            cursor.execute(query, (username,))
        elif email:
            query = "SELECT * FROM users WHERE email = %s"
            cursor.execute(query, (email,))
        else:
            return None
        
        user = cursor.fetchone()
        cursor.close()
        connection.close()
        
        return user
    
    except Error as e:
        print(f"Error getting user: {e}")
        return None

def update_last_login(user_id):
    """Update user's last login timestamp"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        query = "UPDATE users SET last_login = NOW() WHERE user_id = %s"
        cursor.execute(query, (user_id,))
        connection.commit()
        
        cursor.close()
        connection.close()
        return True
    
    except Error as e:
        print(f"Error updating last login: {e}")
        return False

# ============================================================================
# EMOTION SESSION OPERATIONS
# ============================================================================

def save_emotion_tracking(user_id, session_id, emotion, confidence, page, timestamp):
    """Save background emotion tracking data (runs every 20 seconds)"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        query = """
            INSERT INTO emotion_tracking 
            (user_id, session_id, emotion, confidence, page, timestamp) 
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (user_id, session_id, emotion, confidence, page, timestamp))
        connection.commit()
        
        tracking_id = cursor.lastrowid
        cursor.close()
        connection.close()
        
        return tracking_id
    
    except Error as e:
        # Table might not exist yet, create it
        try:
            create_emotion_tracking_table()
            # Retry insert
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (user_id, session_id, emotion, confidence, page, timestamp))
            connection.commit()
            tracking_id = cursor.lastrowid
            cursor.close()
            connection.close()
            return tracking_id
        except:
            print(f"Error saving emotion tracking: {e}")
            return None

def create_emotion_tracking_table():
    """Create emotion_tracking table for background emotion tracking"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        query = """
            CREATE TABLE IF NOT EXISTS emotion_tracking (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                session_id VARCHAR(255),
                emotion VARCHAR(50) NOT NULL,
                confidence FLOAT,
                page VARCHAR(255),
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_user_session (user_id, session_id),
                INDEX idx_timestamp (timestamp)
            )
        """
        cursor.execute(query)
        connection.commit()
        cursor.close()
        connection.close()
        print("✓ emotion_tracking table created")
        return True
    except Error as e:
        print(f"Error creating emotion_tracking table: {e}")
        return False

def save_emotion_session(user_id, emotion, confidence, all_emotions, source_type='camera'):
    """Save emotion detection session with source type (camera, voice, text, chat-text)"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        # Check if emotion_sessions table has source_type column
        # If not, it will use the original schema
        try:
            query = """
                INSERT INTO emotion_sessions 
                (user_id, emotion, confidence, all_emotions, source_type) 
                VALUES (%s, %s, %s, %s, %s)
            """
            all_emotions_json = json.dumps(all_emotions)
            cursor.execute(query, (user_id, emotion, confidence, all_emotions_json, source_type))
        except Error:
            # Fallback to original schema without source_type
            query = """
                INSERT INTO emotion_sessions 
                (user_id, emotion, confidence, all_emotions) 
                VALUES (%s, %s, %s, %s)
            """
            all_emotions_json = json.dumps(all_emotions)
            cursor.execute(query, (user_id, emotion, confidence, all_emotions_json))
        
        connection.commit()
        
        session_id = cursor.lastrowid
        cursor.close()
        connection.close()
        
        return session_id
    
    except Error as e:
        print(f"Error saving emotion session: {e}")
        return None

def get_emotion_history(user_id, limit=100):
    """Get user's emotion history"""
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
            SELECT emotion, confidence, all_emotions, timestamp 
            FROM emotion_sessions 
            WHERE user_id = %s 
            ORDER BY timestamp DESC 
            LIMIT %s
        """
        
        cursor.execute(query, (user_id, limit))
        history = cursor.fetchall()
        
        # Parse JSON for all_emotions
        for record in history:
            if record['all_emotions']:
                record['all_emotions'] = json.loads(record['all_emotions'])
        
        cursor.close()
        connection.close()
        
        return history
    
    except Error as e:
        print(f"Error getting emotion history: {e}")
        return []

def get_user_emotions(user_id, limit=50):
    """Get user's emotion history for self-reflection (alias for get_emotion_history)"""
    return get_emotion_history(user_id, limit)

def get_emotion_statistics(user_id):
    """Get emotion statistics for user"""
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
            SELECT 
                emotion,
                COUNT(*) as count,
                AVG(confidence) as avg_confidence,
                MAX(timestamp) as last_occurrence
            FROM emotion_sessions 
            WHERE user_id = %s 
            GROUP BY emotion
            ORDER BY count DESC
        """
        
        cursor.execute(query, (user_id,))
        stats = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return stats
    
    except Error as e:
        print(f"Error getting emotion statistics: {e}")
        return []

# ============================================================================
# CHAT MESSAGE OPERATIONS
# ============================================================================

def save_chat_message(user_id, user_message, bot_response, api_used='huggingface'):
    """Save chat message"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        query = """
            INSERT INTO chat_messages 
            (user_id, user_message, bot_response, api_used) 
            VALUES (%s, %s, %s, %s)
        """
        
        cursor.execute(query, (user_id, user_message, bot_response, api_used))
        connection.commit()
        
        message_id = cursor.lastrowid
        cursor.close()
        connection.close()
        
        return message_id
    
    except Error as e:
        print(f"Error saving chat message: {e}")
        return None

def get_chat_history(user_id, limit=50):
    """Get user's chat history"""
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
            SELECT user_message, bot_response, api_used, timestamp 
            FROM chat_messages 
            WHERE user_id = %s 
            ORDER BY timestamp DESC 
            LIMIT %s
        """
        
        cursor.execute(query, (user_id, limit))
        history = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return history
    
    except Error as e:
        print(f"Error getting chat history: {e}")
        return []

# ============================================================================
# VR SESSION OPERATIONS
# ============================================================================

def save_vr_session(user_id, game_id, game_name, duration_minutes=None, completed=False):
    """Save VR game session"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        query = """
            INSERT INTO vr_sessions 
            (user_id, game_id, game_name, duration_minutes, completed) 
            VALUES (%s, %s, %s, %s, %s)
        """
        
        cursor.execute(query, (user_id, game_id, game_name, duration_minutes, completed))
        connection.commit()
        
        session_id = cursor.lastrowid
        cursor.close()
        connection.close()
        
        return session_id
    
    except Error as e:
        print(f"Error saving VR session: {e}")
        return None

def get_vr_history(user_id, limit=50):
    """Get user's VR game history"""
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
            SELECT game_id, game_name, duration_minutes, completed, timestamp 
            FROM vr_sessions 
            WHERE user_id = %s 
            ORDER BY timestamp DESC 
            LIMIT %s
        """
        
        cursor.execute(query, (user_id, limit))
        history = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return history
    
    except Error as e:
        print(f"Error getting VR history: {e}")
        return []

# ============================================================================
# DASHBOARD & ANALYTICS
# ============================================================================

def get_dashboard_data(user_id):
    """Get complete dashboard data for user"""
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Total sessions
        cursor.execute(
            "SELECT COUNT(*) as total FROM emotion_sessions WHERE user_id = %s",
            (user_id,)
        )
        total_emotion_sessions = cursor.fetchone()['total']
        
        # Total chats
        cursor.execute(
            "SELECT COUNT(*) as total FROM chat_messages WHERE user_id = %s",
            (user_id,)
        )
        total_chats = cursor.fetchone()['total']
        
        # Total VR sessions
        cursor.execute(
            "SELECT COUNT(*) as total FROM vr_sessions WHERE user_id = %s",
            (user_id,)
        )
        total_vr_sessions = cursor.fetchone()['total']
        
        # Emotion distribution
        cursor.execute("""
            SELECT emotion, COUNT(*) as count 
            FROM emotion_sessions 
            WHERE user_id = %s 
            GROUP BY emotion
        """, (user_id,))
        emotion_distribution = {row['emotion']: row['count'] for row in cursor.fetchall()}
        
        # Most common emotion
        most_common_emotion = max(emotion_distribution, key=emotion_distribution.get) if emotion_distribution else None
        
        # Recent emotions (last 10)
        cursor.execute("""
            SELECT emotion, confidence, timestamp 
            FROM emotion_sessions 
            WHERE user_id = %s 
            ORDER BY timestamp DESC 
            LIMIT 10
        """, (user_id,))
        recent_emotions = cursor.fetchall()
        
        # Get first and latest emotions for comparison
        cursor.execute("""
            SELECT emotion, confidence, timestamp 
            FROM emotion_sessions 
            WHERE user_id = %s 
            ORDER BY timestamp ASC 
            LIMIT 1
        """, (user_id,))
        first_emotion = cursor.fetchone()
        
        cursor.execute("""
            SELECT emotion, confidence, timestamp 
            FROM emotion_sessions 
            WHERE user_id = %s 
            ORDER BY timestamp DESC 
            LIMIT 1
        """, (user_id,))
        latest_emotion = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        return {
            'total_sessions': total_emotion_sessions,
            'total_chats': total_chats,
            'total_vr_sessions': total_vr_sessions,
            'emotion_distribution': emotion_distribution,
            'most_common_emotion': most_common_emotion,
            'recent_emotions': recent_emotions,
            'first_emotion': first_emotion,
            'latest_emotion': latest_emotion
        }
    
    except Error as e:
        print(f"Error getting dashboard data: {e}")
        return None

def calculate_wellness_score(user_id):
    """Calculate overall wellness score for user"""
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Get emotion data (positive emotions score)
        cursor.execute("""
            SELECT 
                SUM(CASE WHEN emotion IN ('happy', 'surprise') THEN confidence ELSE 0 END) as positive_sum,
                SUM(CASE WHEN emotion IN ('anger', 'disgust', 'fear', 'sad') THEN confidence ELSE 0 END) as negative_sum,
                COUNT(*) as total_count
            FROM emotion_sessions 
            WHERE user_id = %s 
            AND timestamp >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        """, (user_id,))
        
        emotion_data = cursor.fetchone()
        
        if emotion_data['total_count'] > 0:
            emotion_score = (emotion_data['positive_sum'] / emotion_data['total_count']) * 100
        else:
            emotion_score = 50.0
        
        # Chat engagement score
        cursor.execute("""
            SELECT COUNT(*) as count 
            FROM chat_messages 
            WHERE user_id = %s 
            AND timestamp >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        """, (user_id,))
        
        chat_count = cursor.fetchone()['count']
        chat_engagement_score = min(chat_count * 10, 100)
        
        # VR participation score
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN completed = TRUE THEN 1 ELSE 0 END) as completed
            FROM vr_sessions 
            WHERE user_id = %s 
            AND timestamp >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        """, (user_id,))
        
        vr_data = cursor.fetchone()
        if vr_data['total'] > 0:
            vr_participation_score = (vr_data['completed'] / vr_data['total']) * 100
        else:
            vr_participation_score = 0.0
        
        # Calculate overall score (weighted average)
        overall_score = (
            emotion_score * 0.4 +
            chat_engagement_score * 0.3 +
            vr_participation_score * 0.3
        )
        
        # Save wellness score
        cursor.execute("""
            INSERT INTO wellness_scores 
            (user_id, overall_score, emotion_score, chat_engagement_score, vr_participation_score)
            VALUES (%s, %s, %s, %s, %s)
        """, (user_id, overall_score, emotion_score, chat_engagement_score, vr_participation_score))
        
        connection.commit()
        cursor.close()
        connection.close()
        
        return {
            'overall_score': round(overall_score, 2),
            'emotion_score': round(emotion_score, 2),
            'chat_engagement_score': round(chat_engagement_score, 2),
            'vr_participation_score': round(vr_participation_score, 2)
        }
    
    except Error as e:
        print(f"Error calculating wellness score: {e}")
        return None

def log_user_event(user_id, event_type, event_data=None, location=''):
    """
    Log user session events (interactions, room entries/exits, emotions)
    
    Args:
        user_id: User identifier
        event_type: Type of event (room_entered, tv_video_played, music_loaded, etc.)
        event_data: Additional event data (JSON)
        location: Page/component where event occurred
    """
    try:
        connection = get_connection()
        if not connection:
            return False
        
        cursor = connection.cursor()
        
        # Create events table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_events (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                event_type VARCHAR(100) NOT NULL,
                event_data JSON,
                location VARCHAR(100),
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_user_id (user_id),
                INDEX idx_event_type (event_type),
                INDEX idx_timestamp (timestamp)
            )
        """)
        
        # Insert event
        event_data_json = json.dumps(event_data) if event_data else None
        
        cursor.execute("""
            INSERT INTO user_events (user_id, event_type, event_data, location)
            VALUES (%s, %s, %s, %s)
        """, (user_id, event_type, event_data_json, location))
        
        connection.commit()
        cursor.close()
        connection.close()
        
        return True
    
    except Error as e:
        print(f"Error logging user event: {e}")
        return False

# ============================================================================
# PSYCHOLOGICAL ASSESSMENT OPERATIONS
# ============================================================================

def save_psychological_assessment(user_id, session_id, scores, responses):
    """Save psychological assessment results"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        query = """
            INSERT INTO psychological_assessments 
            (user_id, session_id, depression_score, anxiety_score, stress_score, 
             overall_wellbeing, responses)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(query, (
            user_id,
            session_id,
            scores['depression']['percentage'],
            scores['anxiety']['percentage'],
            scores['stress']['percentage'],
            scores['overall_wellbeing']['percentage'],
            json.dumps(responses)
        ))
        
        connection.commit()
        assessment_id = cursor.lastrowid
        cursor.close()
        connection.close()
        
        return assessment_id
    
    except Error as e:
        print(f"Error saving psychological assessment: {e}")
        return None

def get_psychological_assessments(user_id, limit=10):
    """Get user's psychological assessment history"""
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
            SELECT * FROM psychological_assessments 
            WHERE user_id = %s 
            ORDER BY timestamp DESC 
            LIMIT %s
        """
        cursor.execute(query, (user_id, limit))
        assessments = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return assessments
    
    except Error as e:
        print(f"Error getting assessments: {e}")
        return []

# ============================================================================
# EMOTION TRACKING OPERATIONS (Entry/Exit)
# ============================================================================

def save_entry_emotion(user_id, session_id, emotion, confidence, probabilities):
    """Save user's emotion when entering the website"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        query = """
            INSERT INTO emotion_summary 
            (user_id, session_id, entry_emotion, entry_confidence, 
             entry_probabilities, entry_time)
            VALUES (%s, %s, %s, %s, %s, NOW())
        """
        
        cursor.execute(query, (
            user_id,
            session_id,
            emotion,
            confidence,
            json.dumps(probabilities)
        ))
        
        connection.commit()
        summary_id = cursor.lastrowid
        cursor.close()
        connection.close()
        
        return summary_id
    
    except Error as e:
        print(f"Error saving entry emotion: {e}")
        return None

def update_exit_emotion(session_id, emotion, confidence, probabilities):
    """Update user's emotion when exiting the website"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        # Get entry emotion
        cursor.execute("""
            SELECT entry_emotion, entry_confidence, entry_time 
            FROM emotion_summary 
            WHERE session_id = %s 
            ORDER BY entry_time DESC 
            LIMIT 1
        """, (session_id,))
        
        entry_data = cursor.fetchone()
        
        if entry_data:
            entry_emotion, entry_confidence, entry_time = entry_data
            
            # Calculate emotion improvement
            improvement = confidence - entry_confidence
            
            # Calculate session duration
            from datetime import datetime
            duration = int((datetime.now() - entry_time).total_seconds() / 60)
            
            # Update exit emotion
            query = """
                UPDATE emotion_summary 
                SET exit_emotion = %s, 
                    exit_confidence = %s, 
                    exit_probabilities = %s,
                    emotion_improvement = %s,
                    session_duration_minutes = %s,
                    exit_time = NOW()
                WHERE session_id = %s
                ORDER BY entry_time DESC
                LIMIT 1
            """
            
            cursor.execute(query, (
                emotion,
                confidence,
                json.dumps(probabilities),
                improvement,
                duration,
                session_id
            ))
            
            connection.commit()
            cursor.close()
            connection.close()
            
            return {
                'success': True,
                'improvement': improvement,
                'duration': duration,
                'entry_emotion': entry_emotion,
                'exit_emotion': emotion
            }
        else:
            cursor.close()
            connection.close()
            return {'success': False, 'error': 'No entry emotion found'}
    
    except Error as e:
        print(f"Error updating exit emotion: {e}")
        return {'success': False, 'error': str(e)}

def get_emotion_summary(user_id, limit=10):
    """Get emotion tracking summary for user"""
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
            SELECT * FROM emotion_summary 
            WHERE user_id = %s 
            ORDER BY entry_time DESC 
            LIMIT %s
        """
        cursor.execute(query, (user_id, limit))
        summaries = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return summaries
    
    except Error as e:
        print(f"Error getting emotion summary: {e}")
        return []

# ============================================================================
# GAME SESSION OPERATIONS
# ============================================================================

def start_game_session(user_id, session_id, game_name, game_url):
    """Start a game session"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        query = """
            INSERT INTO game_sessions 
            (user_id, session_id, game_name, game_url)
            VALUES (%s, %s, %s, %s)
        """
        
        cursor.execute(query, (user_id, session_id, game_name, game_url))
        connection.commit()
        
        game_session_id = cursor.lastrowid
        cursor.close()
        connection.close()
        
        return game_session_id
    
    except Error as e:
        print(f"Error starting game session: {e}")
        return None

def end_game_session(game_session_id, duration_seconds):
    """End a game session"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        query = """
            UPDATE game_sessions 
            SET end_time = NOW(), duration_seconds = %s 
            WHERE game_session_id = %s
        """
        
        cursor.execute(query, (duration_seconds, game_session_id))
        connection.commit()
        
        cursor.close()
        connection.close()
        
        return True
    
    except Error as e:
        print(f"Error ending game session: {e}")
        return False

def get_game_sessions(user_id, limit=20):
    """Get user's game session history"""
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
            SELECT * FROM game_sessions 
            WHERE user_id = %s 
            ORDER BY start_time DESC 
            LIMIT %s
        """
        cursor.execute(query, (user_id, limit))
        sessions = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return sessions
    
    except Error as e:
        print(f"Error getting game sessions: {e}")
        return []# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def test_connection():
    """Test database connection"""
    try:
        connection = get_connection()
        if connection:
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            connection.close()
            print("✓ Database connection test successful")
            return True
        return False
    except Error as e:
        print(f"⚠️  Database connection test failed: {e}")
        return False

def close_pool():
    """Close connection pool"""
    global connection_pool
    if connection_pool:
        connection_pool.close()
        print("✓ Connection pool closed")

# ============================================================================
# MAIN (For testing)
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🗄️  DATABASE SETUP - NEUROBLOOM")
    print("="*70 + "\n")
    
    # Initialize database
    if initialize_database():
        # Test connection
        test_connection()
        
        # Close pool
        close_pool()
    else:
        print("\n❌ Database initialization failed!")
        print("\nPlease check:")
        print("1. MySQL server is running")
        print("2. Database credentials are correct")
        print("3. User has necessary permissions")
    
    print("\n" + "="*70 + "\n")
