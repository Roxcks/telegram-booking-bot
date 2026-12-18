from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "fitness.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS workouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sport TEXT NOT NULL,
                trainer TEXT NOT NULL,
                starts_at TEXT NOT NULL,
                capacity INTEGER NOT NULL CHECK (capacity > 0)
            );

            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                workout_id INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, workout_id),
                FOREIGN KEY (workout_id) REFERENCES workouts(id) ON DELETE CASCADE
            );
            """
        )


def seed_demo_workouts() -> None:
    demo_items = [
        ("TRX", "Анна", "Завтра, 18:00", 15),
        ("Йога", "Мария", "Завтра, 19:30", 12),
        ("Функциональный тренинг", "Дмитрий", "Пятница, 10:00", 10),
    ]
    with get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) AS cnt FROM workouts").fetchone()["cnt"]
        if count == 0:
            conn.executemany(
                "INSERT INTO workouts (sport, trainer, starts_at, capacity) VALUES (?, ?, ?, ?)",
                demo_items,
            )