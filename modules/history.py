from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parents[1] / "database" / "agriculture.db"


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH, timeout=15)


def init_db():
    with _connect() as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            module TEXT NOT NULL,
            input_summary TEXT NOT NULL,
            result TEXT NOT NULL
        )""")


def save_record(module: str, input_summary: str, result: str):
    with _connect() as connection:
        connection.execute(
            "INSERT INTO history(module, input_summary, result) VALUES (?, ?, ?)",
            (str(module), str(input_summary), str(result)),
        )


def load_history(limit: int = 200):
    with _connect() as connection:
        return connection.execute(
            "SELECT created_at, module, input_summary, result FROM history ORDER BY id DESC LIMIT ?",
            (int(limit),),
        ).fetchall()


def history_count():
    with _connect() as connection:
        return int(connection.execute("SELECT COUNT(*) FROM history").fetchone()[0])
