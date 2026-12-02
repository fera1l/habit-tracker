# app.py — stats-api: сервис статистики.
# Не имеет своей базы — собирает данные из habits-api по HTTP и считает аналитику.
import os
from datetime import date, timedelta

import requests
from flask import Flask, jsonify

app = Flask(__name__)

HABITS_API_URL = os.getenv("HABITS_API_URL", "http://habits-api:5000")


def best_streak(days):
    """Самая длинная серия подряд идущих дней за всё время."""
    if not days:
        return 0
    days = sorted(set(days))
    best = run = 1
    for prev, cur in zip(days, days[1:]):
        run = run + 1 if cur - prev == timedelta(days=1) else 1
        best = max(best, run)
    return best


def week_completion(days):
    """Процент отмеченных дней за последние 7 дней."""
    week = {date.today() - timedelta(days=i) for i in range(7)}
    done = len(set(days) & week)
    return round(done / 7 * 100)


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "stats-api"})


@app.route("/api/stats")
def stats():
    # 1. Забираем список привычек из habits-api
    resp = requests.get(f"{HABITS_API_URL}/api/habits", timeout=5)
    resp.raise_for_status()
    habits = resp.json()

    # 2. По каждой привычке забираем отметки и считаем аналитику
    per_habit = []
    total_marks = 0
    for h in habits:
        marks_resp = requests.get(f"{HABITS_API_URL}/api/habits/{h['id']}/marks", timeout=5)
        marks_resp.raise_for_status()
        days = [date.fromisoformat(d) for d in marks_resp.json()["marks"]]
        total_marks += len(days)
        per_habit.append({
            "id": h["id"],
            "name": h["name"],
            "current_streak": h["current_streak"],
            "best_streak": best_streak(days),
            "week_completion_pct": week_completion(days),
            "total_marks": len(days),
        })

    # 3. Общая сводка по системе
    return jsonify({
        "total_habits": len(habits),
        "total_marks": total_marks,
        "done_today": sum(1 for h in habits if h["done_today"]),
        "per_habit": per_habit,
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
