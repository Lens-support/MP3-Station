import os
import sqlite3
from contextlib import closing

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(os.path.dirname(BASE_DIR), "database", "music.db")

class DuplicateTrackError(Exception):
    pass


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
                name TEXT,
                country TEXT
            );

            CREATE TABLE IF NOT EXISTS Albums (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                Artist_id INTEGER,
                release_date TEXT,
                cover_path TEXT,

                FOREIGN KEY (Artist_id)
                    REFERENCES Artists(id)
                    ON DELETE RESTRICT
            );

            CREATE TABLE IF NOT EXISTS tracks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                album_id INTEGER,
                track_number INTEGER,
                duration INTEGER,
                file_path TEXT,
                sha256 TEXT,

                FOREIGN KEY (album_id)
                   REFERENCES Albums(id)
                   ON DELETE SET NULL
           );

            CREATE TABLE IF NOT EXISTS playlist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS playlist_tracks (
                playlist_id INTEGER,
                track_id INTEGER,
                position INTEGER,

                PRIMARY KEY (playlist_id, track_id),

                FOREIGN KEY (playlist_id)
                    REFERENCES playlist(id)
                    ON DELETE CASCADE,

                FOREIGN KEY (track_id)
                    REFERENCES tracks(id)
                    ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_tracks_album
            ON tracks(album_id);

            CREATE INDEX IF NOT EXISTS idx_albums_artist
            ON Albums(Artist_id);

            CREATE INDEX IF NOT EXISTS idx_playlist_tracks_position
            ON playlist_tracks(playlist_id, position);
        """)

        columns = conn.execute(
            "PRAGMA table_info(tracks)"
        ).fetchall()

        column_names = [column[1] for column in columns]

        if "sha256" not in column_names:
            conn.execute(
                "ALTER TABLE tracks ADD COLUMN sha256 TEXT"
            )

        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_tracks_sha256
            ON tracks(sha256)
            WHERE sha256 IS NOT NULL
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


def add_track(meta, path, sha256):

    with closing(_connect()) as conn, conn:

        existing = conn.execute(
            "SELECT id FROM tracks WHERE sha256 = ?",
            (sha256,)
        ).fetchone()

        if existing:
            raise DuplicateTrackError(
                "Ce morceau existe déjà dans la bibliothèque."
            )

        artist_id = _get_or_create_artist(conn, meta["artist"])

        album_id = _get_or_create_album(
            conn,
            meta["album"],
            artist_id,
            meta["year"]
        )

        track_id = conn.execute(
            """
            INSERT INTO tracks (
                title,
                album_id,
                track_number,
                duration,
                file_path,
                sha256
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                meta["title"],
                album_id,
                meta["track"],
                meta["duration"],
                path,
                sha256
            )
        ).lastrowid

        return track_id, album_id




def update_path(track_id, new_path):
    with closing(_connect()) as conn, conn:
        conn.execute("UPDATE tracks SET file_path = ? WHERE id = ?", (new_path, track_id))

def get_library_tracks():
    with closing(_connect()) as conn:
        return conn.execute("""
            SELECT
                tracks.id,
                tracks.title,
                tracks.file_path,
                tracks.duration,
                tracks.track_number,
                Artists.name AS artist,
                Albums.title AS album,
                Albums.cover_path AS cover_path

            FROM tracks

            LEFT JOIN Albums
                ON tracks.album_id = Albums.id

            LEFT JOIN Artists
                ON Albums.Artist_id = Artists.id

            ORDER BY Artists.name, Albums.title, tracks.track_number
        """).fetchall()


def search_tracks(query):
    if not query or not query.strip():
        return []

    search = f"%{query.strip()}%"

    with closing(_connect()) as conn:
        return conn.execute("""
            SELECT
                tracks.id,
                tracks.title,
                tracks.file_path,
                tracks.duration,
                tracks.track_number,
                Artists.name AS artist,
                Albums.title AS album,
                Albums.cover_path AS cover_path

            FROM tracks

            LEFT JOIN Albums
                ON tracks.album_id = Albums.id

            LEFT JOIN Artists
                ON Albums.Artist_id = Artists.id

            WHERE
                tracks.title LIKE ?
                OR Artists.name LIKE ?
                OR Albums.title LIKE ?

            ORDER BY Artists.name, Albums.title, tracks.track_number
        """, (search, search, search)).fetchall()


def update_album_cover(album_id, cover_path):

    if not cover_path:
        return

    with closing(_connect()) as conn, conn:
        conn.execute(
            "UPDATE Albums SET cover_path = ? WHERE id = ?",
            (cover_path, album_id)
        )

def get_album_cover(album_id):

    with closing(_connect()) as conn:
        row = conn.execute(
            "SELECT cover_path FROM Albums WHERE id = ?",
            (album_id,)
        ).fetchone()

        return row[0] if row else None