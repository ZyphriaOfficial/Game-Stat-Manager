# database.py
import sqlite3
import os
from datetime import datetime

DB_FILE = "stat_tracker_favorites.db"

def init_db():
    """Initializes the SQLite database and creates tables if they don't exist."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Create favorites table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_name TEXT NOT NULL,
            player_identifier TEXT NOT NULL,
            player_display_name TEXT NOT NULL, -- The name user typed/API returned
            added_date TEXT NOT NULL,
            UNIQUE(game_name, player_identifier) -- Prevent duplicate favorites
        )
    """)

    # Create history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_name TEXT NOT NULL,
            player_identifier TEXT NOT NULL,
            player_display_name TEXT NOT NULL,
            last_searched_date TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_favorite(game_name, player_identifier, player_display_name):
    """Adds a player to favorites. Returns True if added, False if already exists."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    added_date = datetime.now().isoformat()
    try:
        cursor.execute("INSERT INTO favorites (game_name, player_identifier, player_display_name, added_date) VALUES (?, ?, ?, ?)",
                       (game_name, player_identifier, player_display_name, added_date))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Player already favorited
        return False
    finally:
        conn.close()

def remove_favorite(game_name, player_identifier):
    """Removes a player from favorites."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM favorites WHERE game_name = ? AND player_identifier = ?",
                   (game_name, player_identifier))
    conn.commit()
    conn.close()

def get_favorites(game_name=None):
    """Retrieves favorited players, optionally filtered by game_name."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    if game_name:
        cursor.execute("SELECT game_name, player_identifier, player_display_name FROM favorites WHERE game_name = ? ORDER BY added_date DESC", (game_name,))
    else:
        cursor.execute("SELECT game_name, player_identifier, player_display_name FROM favorites ORDER BY added_date DESC")
    favorites = [{"game_name": row[0], "player_identifier": row[1], "player_display_name": row[2]} for row in cursor.fetchall()]
    conn.close()
    return favorites

def is_favorite(game_name, player_identifier):
    """Checks if a player is already favorited."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM favorites WHERE game_name = ? AND player_identifier = ?",
                   (game_name, player_identifier))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists

def add_to_history(game_name, player_identifier, player_display_name):
    """Adds or updates a player in the search history, keeping only latest entry."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    last_searched_date = datetime.now().isoformat()

    # Remove older entries for the same player before inserting a new one
    cursor.execute("DELETE FROM history WHERE game_name = ? AND player_identifier = ?",
                   (game_name, player_identifier))

    cursor.execute("INSERT INTO history (game_name, player_identifier, player_display_name, last_searched_date) VALUES (?, ?, ?, ?)",
                   (game_name, player_identifier, player_display_name, last_searched_date))
    conn.commit()
    conn.close()

def get_history(game_name=None, limit=10):
    """Retrieves recent search history, optionally filtered by game_name and limited."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    if game_name:
        cursor.execute("SELECT game_name, player_identifier, player_display_name FROM history WHERE game_name = ? ORDER BY last_searched_date DESC LIMIT ?", (game_name, limit))
    else:
        cursor.execute("SELECT game_name, player_identifier, player_display_name FROM history ORDER BY last_searched_date DESC LIMIT ?", (limit,))
    history = [{"game_name": row[0], "player_identifier": row[1], "player_display_name": row[2]} for row in cursor.fetchall()]
    conn.close()
    return history

def clear_history_by_game(game_name):
    """Clears all entries from the search history for a specific game."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history WHERE game_name = ?", (game_name,))
    conn.commit()
    conn.close()

# Note: init_db is now called from main.py