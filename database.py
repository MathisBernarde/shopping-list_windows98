import sqlite3
from flask import g

DATABASE = 'sqlite.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.execute("PRAGMA foreign_keys = ON;")
        db.row_factory = sqlite3.Row
    return db

def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    db = sqlite3.connect(DATABASE)
    db.execute("PRAGMA foreign_keys = ON;")
    cursor = db.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            registration_date DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create lists table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS lists (
            list_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title VARCHAR(100) NOT NULL,
            creation_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            color VARCHAR(20),
            FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
        )
    ''')
    
    # Create items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            list_id INTEGER NOT NULL,
            name VARCHAR(200) NOT NULL,
            quantity VARCHAR(50),
            category VARCHAR(50),
            is_done BOOLEAN DEFAULT 0,
            due_date DATE,
            FOREIGN KEY (list_id) REFERENCES lists (list_id) ON DELETE CASCADE
        )
    ''')
    
    # Create login_attempts table for brute force protection
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS login_attempts (
            ip_address VARCHAR(50),
            username VARCHAR(50),
            attempt_time DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    db.commit()
    db.close()

def query_db(query, args=(), one=False):
    cur = get_db().execute(query, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv

def execute_db(query, args=()):
    db = get_db()
    cur = db.execute(query, args)
    db.commit()
    last_id = cur.lastrowid
    cur.close()
    return last_id
