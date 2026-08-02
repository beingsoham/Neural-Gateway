"""
Lightweight SQLite logging - mainly so you have a persistent record of
requests to show judges ("here's 40 minutes of real traffic") even if
the gateway process restarts. Not used for hot-path decisions - those
stay in-memory (cache.py, prediction.py) for speed.
"""

import sqlite3
import time
from pathlib import Path

_DB_PATH = Path(__file__).parent.parent / "neuralgateway.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS request_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL NOT NULL,
            client_id TEXT,
            api_name TEXT,
            source TEXT,          -- cache | backend | healed-retry | healed-fallback | stale-cache
            latency_ms REAL,
            was_anomaly INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def log_request(client_id: str, api_name: str, source: str, latency_ms: float, was_anomaly: bool) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO request_log (timestamp, client_id, api_name, source, latency_ms, was_anomaly) VALUES (?, ?, ?, ?, ?, ?)",
        (time.time(), client_id, api_name, source, latency_ms, int(was_anomaly)),
    )
    conn.commit()
    conn.close()


def get_recent_requests(limit: int = 50) -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM request_log ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]
