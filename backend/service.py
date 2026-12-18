import sqlite3
from backend.db import get_connection


def list_workouts() -> list[dict]:
    query = """
        SELECT
            w.id,
            w.sport,
            w.trainer,
            w.starts_at,
            w.capacity,
            COUNT(b.id) AS booked_count,
            w.capacity - COUNT(b.id) AS free_spots
        FROM workouts w
        LEFT JOIN bookings b ON b.workout_id = w.id
        GROUP BY w.id
        ORDER BY w.id
    """
    with get_connection() as conn:
        rows = conn.execute(query).fetchall()
    return [dict(row) for row in rows]


def book_workout(user_id: int, workout_id: int) -> tuple[bool, str]:
    with get_connection() as conn:
        workout = conn.execute(
            """
            SELECT
                w.id,
                w.sport,
                w.capacity,
                COUNT(b.id) AS booked_count
            FROM workouts w
            LEFT JOIN bookings b ON b.workout_id = w.id
            WHERE w.id = ?
            GROUP BY w.id
            """,
            (workout_id,),
        ).fetchone()

        if workout is None:
            return False, "Тренировка не найдена"

        if workout["booked_count"] >= workout["capacity"]:
            return False, "Свободных мест больше нет"

        try:
            conn.execute(
                "INSERT INTO bookings (user_id, workout_id) VALUES (?, ?)",
                (user_id, workout_id),
            )
        except sqlite3.IntegrityError:
            return False, "Ты уже записан на эту тренировку"

    return True, f"Запись на «{workout['sport']}» подтверждена"