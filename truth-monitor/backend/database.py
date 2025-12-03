import sqlite3
from datetime import datetime
from config import DATABASE_PATH

def init_db():
    """Initialize the database with required tables."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            media_source TEXT NOT NULL,
            daily_score REAL NOT NULL,
            article_count INTEGER NOT NULL,
            justification TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(date, media_source)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS article_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            media_source TEXT NOT NULL,
            article_title TEXT,
            article_url TEXT,
            accuracy_score REAL NOT NULL,
            justification TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def save_daily_score(date, media_source, daily_score, article_count, justification):
    """Save or update daily score for a media source."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT OR REPLACE INTO daily_scores 
        (date, media_source, daily_score, article_count, justification)
        VALUES (?, ?, ?, ?, ?)
    ''', (date, media_source, daily_score, article_count, justification))
    
    conn.commit()
    conn.close()

def save_article_score(date, media_source, title, url, score, justification, preview_text=''):
    """Save individual article score."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Add preview_text column if it doesn't exist
    try:
        cursor.execute('ALTER TABLE article_scores ADD COLUMN preview_text TEXT')
    except:
        pass  # Column already exists
    
    cursor.execute('''
        INSERT INTO article_scores 
        (date, media_source, article_title, article_url, accuracy_score, justification, preview_text)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (date, media_source, title, url, score, justification, preview_text))
    
    conn.commit()
    conn.close()

def get_scores_by_date_range(start_date, end_date):
    """Get all daily scores within a date range."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM daily_scores 
        WHERE date BETWEEN ? AND ?
        ORDER BY date ASC
    ''', (start_date, end_date))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_article_scores_by_date(date, media_source):
    """Get all article scores for a specific date and media source."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM article_scores 
        WHERE date = ? AND media_source = ?
        ORDER BY accuracy_score DESC
    ''', (date, media_source))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]
