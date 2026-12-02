# app.py — habits-api: сервис привычек и отметок (CRUD + PostgreSQL)
import os
import time
from datetime import date, timedelta

import psycopg2
import psycopg2.extras
from flask import Flask, jsonify, request

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "dbname": os.getenv("DB_NAME", "habits"),
    "user": os.getenv("DB_USER", "habits"),
    "password": os.getenv("DB_PASSWORD", "habits_secret"),
}


def get_conn():
    return psycopg2.connect(**DB_CONFIG)


def init_db(retries=30):
    """Ждём PostgreSQL и создаём таблицы, если их нет."""
    for attempt in range(retries):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS habits (
                    id          SERIAL PRIMARY KEY,
                    name        TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    created_at  TIMESTAMP NOT NULL DEFAULT now()
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS marks (
                    id       SERIAL PRIMARY KEY,
                    habit_id INTEGER NOT NULL REFERENCES habits(id) ON DELETE CASCADE,
                    day      DATE NOT NULL,
                    UNIQUE (habit_id, day)
                )
            """)
            conn.commit()
            cur.close()
            conn.close()
            app.logger.info("База готова")
            return
        except Exception as exc:
            app.logger.warning("Жду PostgreSQL (%s/%s): %s", attempt + 1, retries, exc)
            time.sleep(1)
    raise RuntimeError("PostgreSQL так и не поднялся")


def current_streak(mark_days):
    """Серия подряд идущих дней, заканчивающаяся сегодня или вчера."""
    days = set(mark_days)
    if not days:
        return 0
    start = date.today()
    if start not in days:
        start -= timedelta(days=1)  # сегодня ещё не отметили — считаем от вчера
    streak = 0
    while start in days:
        streak += 1
        start -= timedelta(days=1)
    return streak


init_db()


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "habits-api"})


@app.route("/api/habits", methods=["GET"])
def list_habits():
    conn = get_conn()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("SELECT id, name, description, created_at FROM habits ORDER BY id")
    habits = cur.fetchall()
    cur.execute("SELECT habit_id, day FROM marks")
    marks_by_habit = {}
    for row in cur.fetchall():
        marks_by_habit.setdefault(row["habit_id"], []).append(row["day"])
    cur.close()
    conn.close()

    today = date.today()
    result = []
    for h in habits:
        days = marks_by_habit.get(h["id"], [])
        result.append({
            "id": h["id"],
            "name": h["name"],
            "description": h["description"],
            "created_at": h["created_at"].isoformat(),
            "done_today": today in days,
            "current_streak": current_streak(days),
            "total_marks": len(days),
        })
    return jsonify(result)


@app.route("/api/habits", methods=["POST"])
def create_habit():
    data = request.get_json(force=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "Поле name обязательно"}), 400
    description = (data.get("description") or "").strip()

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO habits (name, description) VALUES (%s, %s) RETURNING id",
        (name, description),
    )
    habit_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"id": habit_id, "name": name, "description": description}), 201


@app.route("/api/habits/<int:habit_id>", methods=["DELETE"])
def delete_habit(habit_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM habits WHERE id = %s RETURNING id", (habit_id,))
    deleted = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    if not deleted:
        return jsonify({"error": "Привычка не найдена"}), 404
    return jsonify({"deleted": habit_id})


@app.route("/api/habits/<int:habit_id>/check", methods=["POST"])
def check_habit(habit_id):
    data = request.get_json(silent=True) or {}
    day = data.get("day") or date.today().isoformat()

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id FROM habits WHERE id = %s", (habit_id,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        return jsonify({"error": "Привычка не найдена"}), 404
    cur.execute(
        "INSERT INTO marks (habit_id, day) VALUES (%s, %s) ON CONFLICT (habit_id, day) DO NOTHING",
        (habit_id, day),
    )
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"habit_id": habit_id, "day": day, "done": True})


@app.route("/api/habits/<int:habit_id>/check/today", methods=["DELETE"])
def uncheck_today(habit_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM marks WHERE habit_id = %s AND day = %s",
        (habit_id, date.today()),
    )
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"habit_id": habit_id, "done": False})


@app.route("/api/habits/<int:habit_id>/marks", methods=["GET"])
def habit_marks(habit_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT day FROM marks WHERE habit_id = %s ORDER BY day", (habit_id,))
    days = [row[0].isoformat() for row in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify({"habit_id": habit_id, "marks": days})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
