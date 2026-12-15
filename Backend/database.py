import sqlite3
from pathlib import Path

project_path = Path(__file__).resolve().parent.parent
db_path = project_path / "database" / "music.db"
music_db = sqlite3.connect(db_path)
db_path.parent.mkdir(parents=True, exist_ok=True)

connection = sqlite3.connect(db_path)
connection.execute("PRAGMA foreign_keys = ON")
connection.execute("""
CREATE TABLE IF NOT EXISTS artists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    country TEXT
)
""")

connection.commit()
connection.close()
print("Database initialized!")
