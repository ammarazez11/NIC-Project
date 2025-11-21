import sqlite3
import os

DB_FILE = "nic_app.db"

def init_db():
    """Initializes the database and creates the settings table if it doesn't exist."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            api_key TEXT,
            theme_mode TEXT DEFAULT 'Dark'
        )
    ''')
    
    # Ensure the single row exists
    cursor.execute("INSERT OR IGNORE INTO settings (id, api_key, theme_mode) VALUES (1, '', 'Dark')")
    
    conn.commit()
    conn.close()

def get_settings():
    """Retrieves the current settings."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT api_key, theme_mode FROM settings WHERE id = 1")
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {"api_key": row[0], "theme_mode": row[1]}
    return {"api_key": "", "theme_mode": "Dark"}

def save_settings(api_key=None, theme_mode=None):
    """Updates the settings. Pass None to keep existing value."""
    current = get_settings()
    new_key = api_key if api_key is not None else current["api_key"]
    new_theme = theme_mode if theme_mode is not None else current["theme_mode"]
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE settings SET api_key = ?, theme_mode = ? WHERE id = 1", (new_key, new_theme))
    conn.commit()
    conn.close()
