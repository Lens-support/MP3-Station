import os
import sqlite3
from contextlib import closing

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(os.path.dirname(BASE_DIR), "Database", "music.db")


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with closing(_connect()) as conn, conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS Artists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT, country TEXT
            );
            CREATE TABLE IF NOT EXISTS Albums (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT, Artist_id INTEGER,
                release_date TEXT, cover_path TEXT
            );
            CREATE TABLE IF NOT EXISTS tracks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT, album_id INTEGER,
                track_number INTEGER, duration INTEGER, file_path TEXT
            );
            CREATE TABLE IF NOT EXISTS playlist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT, created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS playlist_tracks (
                playlist_id INTEGER, track_id INTEGER, position INTEGER
            );
        """)


def _get_or_create_artist(conn, name):
    row = conn.execute("SELECT id FROM Artists WHERE name = ?", (name,)).fetchone()
    if row:
        return row[0]
    return conn.execute("INSERT INTO Artists (name) VALUES (?)", (name,)).lastrowid


def _get_or_create_album(conn, title, artist_id, year):
    row = conn.execute(
        "SELECT id FROM Albums WHERE title = ? AND Artist_id = ?", (title, artist_id)
    ).fetchone()
    if row:
        return row[0]
    return conn.execute(
        "INSERT INTO Albums (title, Artist_id, release_date) VALUES (?, ?, ?)",
        (title, artist_id, year),
    ).lastrowid


def add_track(meta, path):
    with closing(_connect()) as conn, conn:
        artist_id = _get_or_create_artist(conn, meta["artist"])
        album_id = _get_or_create_album(conn, meta["album"], artist_id, meta["year"])
        return conn.execute(
            "INSERT INTO tracks (title, album_id, track_number, duration, file_path) "
            "VALUES (?, ?, ?, ?, ?)",
            (meta["title"], album_id, meta["track"], meta["duration"], path),
        ).lastrowid


def update_path(track_id, new_path):
    with closing(_connect()) as conn, conn:
        conn.execute("UPDATE tracks SET file_path = ? WHERE id = ?", (new_path, track_id))