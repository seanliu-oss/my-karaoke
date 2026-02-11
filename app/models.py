"""Database models and operations."""
import sqlite3
import json
from datetime import datetime
from flask import current_app, g


def get_db():
    """Get database connection."""
    if 'db' not in g:
        g.db = sqlite3.connect(
            current_app.config['DATABASE'],
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    """Close database connection."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    """Initialize the database schema."""
    db = get_db()
    db.execute('''
        CREATE TABLE IF NOT EXISTS songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            youtube_id TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            artist TEXT,
            duration INTEGER,
            thumbnail_url TEXT,
            file_path TEXT NOT NULL,
            download_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            metadata_json TEXT
        )
    ''')
    db.commit()


class Song:
    """Song model."""
    
    @staticmethod
    def find_by_youtube_id(youtube_id):
        """Find song by YouTube ID."""
        db = get_db()
        row = db.execute(
            'SELECT * FROM songs WHERE youtube_id = ?',
            (youtube_id,)
        ).fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def create(youtube_id, title, artist, duration, thumbnail_url, file_path, metadata):
        """Create a new song record."""
        db = get_db()
        cursor = db.execute(
            '''INSERT INTO songs (youtube_id, title, artist, duration, thumbnail_url, file_path, metadata_json)
               VALUES (?, ?, ?, ?, ?, ?, ?)''',
            (youtube_id, title, artist, duration, thumbnail_url, file_path, json.dumps(metadata))
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_by_id(song_id):
        """Get song by ID."""
        db = get_db()
        row = db.execute('SELECT * FROM songs WHERE id = ?', (song_id,)).fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def all():
        """Get all songs."""
        db = get_db()
        rows = db.execute('SELECT * FROM songs ORDER BY download_date DESC').fetchall()
        return [dict(row) for row in rows]
