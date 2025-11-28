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
            theme_mode TEXT DEFAULT 'Dark',
            model_name TEXT DEFAULT 'gemini-2.5-flash'
        )
    ''')
    
    # Migration: Check if model_name column exists, if not add it
    # This must be done BEFORE the INSERT statement below
    cursor.execute("PRAGMA table_info(settings)")
    columns = [info[1] for info in cursor.fetchall()]
    if "model_name" not in columns:
        try:
            cursor.execute("ALTER TABLE settings ADD COLUMN model_name TEXT DEFAULT 'gemini-2.5-flash'")
            print("Migrated database: Added model_name column.")
        except Exception as e:
            print(f"Migration error: {e}")

    # Ensure the single row exists
    cursor.execute("INSERT OR IGNORE INTO settings (id, api_key, theme_mode, model_name) VALUES (1, '', 'Dark', 'gemini-2.5-flash')")
    
    conn.commit()
    conn.close()

def get_settings():
    """Retrieves the current settings."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT api_key, theme_mode, model_name FROM settings WHERE id = 1")
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {"api_key": row[0], "theme_mode": row[1], "model_name": row[2]}
    return {"api_key": "", "theme_mode": "Dark", "model_name": "gemini-2.5-flash"}

def save_settings(api_key=None, theme_mode=None, model_name=None):
    """Updates the settings. Pass None to keep existing value."""
    current = get_settings()
    new_key = api_key if api_key is not None else current["api_key"]
    new_theme = theme_mode if theme_mode is not None else current["theme_mode"]
    new_model = model_name if model_name is not None else current.get("model_name", "gemini-2.5-flash")
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE settings SET api_key = ?, theme_mode = ?, model_name = ? WHERE id = 1", (new_key, new_theme, new_model))
    conn.commit()
    conn.close()
