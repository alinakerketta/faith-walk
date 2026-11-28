"""Database setup: the SQLite connection, table definitions and starter content."""
import sqlite3

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    expires_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    description TEXT,
    location    TEXT,
    starts_at   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS teachings (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    title        TEXT NOT NULL,
    scripture    TEXT,
    body         TEXT NOT NULL,
    published_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

# Starter content so the Events and Teachings sections aren't empty.
# Only inserted when the tables are empty. Replace with your own content
# (see README for how to edit the database).
STARTER_EVENTS = [
    ("Sunday Worship Service", "Praise, prayer and the Word together.", "Main Hall", "2026-11-08 09:00"),
    ("Midweek Prayer Night", "An evening of prayer and worship.", "Fellowship Room", "2026-11-11 18:30"),
]

STARTER_TEACHINGS = [
    ("Walking by Faith", "Hebrews 11:1", "Replace this starter teaching with your own message."),
]


def get_db():
    """Return this request's database connection, opening it on first use."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _seed(db):
    if db.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO events (title, description, location, starts_at) VALUES (?, ?, ?, ?)",
            STARTER_EVENTS,
        )
    if db.execute("SELECT COUNT(*) FROM teachings").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO teachings (title, scripture, body) VALUES (?, ?, ?)",
            STARTER_TEACHINGS,
        )


def init_db(app):
    """Create the tables and starter content if they don't exist yet. Safe to run every start."""
    with app.app_context():
        db = get_db()
        db.executescript(SCHEMA)
        _seed(db)
        db.commit()