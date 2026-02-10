import json
import os
import sqlite3

from app.config import settings

DB_PATH = settings.db_path


def get_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS user_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS saved_tickers (
            symbol TEXT PRIMARY KEY,
            name TEXT DEFAULT '',
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS news_tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            tag TEXT NOT NULL,
            UNIQUE(category, tag)
        );
        CREATE TABLE IF NOT EXISTS unrest_keywords (
            keyword TEXT PRIMARY KEY
        );
    """)

    # Seed defaults if empty
    cursor = conn.execute("SELECT COUNT(*) FROM user_settings")
    if cursor.fetchone()[0] == 0:
        defaults = {
            "location_name": settings.default_location,
            "latitude": str(settings.default_lat),
            "longitude": str(settings.default_lon),
            "theme": "dark",
            "weather_refresh": str(settings.weather_refresh_minutes),
            "news_refresh": str(settings.news_refresh_minutes),
            "finance_refresh": str(settings.finance_refresh_minutes),
            "unrest_refresh": str(settings.unrest_refresh_minutes),
        }
        conn.executemany(
            "INSERT OR IGNORE INTO user_settings (key, value) VALUES (?, ?)",
            defaults.items(),
        )

    cursor = conn.execute("SELECT COUNT(*) FROM saved_tickers")
    if cursor.fetchone()[0] == 0:
        for symbol in settings.default_tickers.split(","):
            conn.execute(
                "INSERT OR IGNORE INTO saved_tickers (symbol) VALUES (?)",
                (symbol.strip(),),
            )

    cursor = conn.execute("SELECT COUNT(*) FROM unrest_keywords")
    if cursor.fetchone()[0] == 0:
        for kw in settings.unrest_keywords.split(","):
            conn.execute(
                "INSERT OR IGNORE INTO unrest_keywords (keyword) VALUES (?)",
                (kw.strip(),),
            )

    conn.commit()
    conn.close()


def get_setting(key: str, default: str = "") -> str:
    conn = get_db()
    row = conn.execute(
        "SELECT value FROM user_settings WHERE key = ?", (key,)
    ).fetchone()
    conn.close()
    return row["value"] if row else default


def set_setting(key: str, value: str):
    conn = get_db()
    conn.execute(
        "INSERT OR REPLACE INTO user_settings (key, value) VALUES (?, ?)",
        (key, value),
    )
    conn.commit()
    conn.close()


def get_all_settings() -> dict:
    conn = get_db()
    rows = conn.execute("SELECT key, value FROM user_settings").fetchall()
    conn.close()
    return {row["key"]: row["value"] for row in rows}


def get_tickers() -> list[str]:
    conn = get_db()
    rows = conn.execute("SELECT symbol FROM saved_tickers ORDER BY symbol").fetchall()
    conn.close()
    return [row["symbol"] for row in rows]


def add_ticker(symbol: str):
    conn = get_db()
    conn.execute(
        "INSERT OR IGNORE INTO saved_tickers (symbol) VALUES (?)",
        (symbol.upper(),),
    )
    conn.commit()
    conn.close()


def remove_ticker(symbol: str):
    conn = get_db()
    conn.execute("DELETE FROM saved_tickers WHERE symbol = ?", (symbol.upper(),))
    conn.commit()
    conn.close()


def get_unrest_keywords() -> list[str]:
    conn = get_db()
    rows = conn.execute("SELECT keyword FROM unrest_keywords ORDER BY keyword").fetchall()
    conn.close()
    return [row["keyword"] for row in rows]


def add_unrest_keyword(keyword: str):
    conn = get_db()
    conn.execute(
        "INSERT OR IGNORE INTO unrest_keywords (keyword) VALUES (?)",
        (keyword.lower().strip(),),
    )
    conn.commit()
    conn.close()


def remove_unrest_keyword(keyword: str):
    conn = get_db()
    conn.execute("DELETE FROM unrest_keywords WHERE keyword = ?", (keyword.lower().strip(),))
    conn.commit()
    conn.close()
