# make_architecture_png.py — экспорт C4-схемы в PNG (3 уровня на одном листе)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

COLORS = {
    "user": "#dae8fc",
    "system": "#d5e8d4",
    "api": "#ffe6cc",
    "db": "#f8cecc",
}
EDGES = {"user": "#6c8ebf", "system": "#82b366", "api": "#d79b00", "db": "#b85450"}

fig, axes = plt.subplots(1, 3, figsize=(19, 7))
fig.patch.set_facecolor("white")


def box(ax, x, y, w, h, title, sub, kind):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.06",
        facecolor=COLORS[kind], edgecolor=EDGES[kind], linewidth=2,
    ))
    ax.text(x + w / 2, y + h - 0.16, title, ha="center", va="top",
            fontsize=11, fontweight="bold")
    if sub:
        ax.text(x + w / 2, y + h - 0.42, sub, ha="center", va="top", fontsize=9)


def arrow(ax, x1, y1, x2, y2, label="", lx=0.0, ly=0.0):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>", mutation_scale=18,
        color="#555555", linewidth=1.6, shrinkA=2, shrinkB=2,
    ))
    if label:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label,
                ha="center", va="center", fontsize=8.5, color="#333333",
                bbox=dict(facecolor="white", edgecolor="none", pad=1))


# ---------- C4-1: Context ----------
ax = axes[0]
ax.set_title("C4 · Уровень 1: System Context", fontsize=13, fontweight="bold", pad=14)
box(ax, 0.5, 2.6, 2.2, 1.5, "Пользователь", "студент, формирует\nпривычки", "user")
box(ax, 4.3, 2.4, 3.2, 1.9, "Система «Трекер привычек»",
    "учёт привычек, отметки\nвыполнения, стрики\nи статистика", "system")
arrow(ax, 2.7, 3.35, 4.3, 3.35, "добавляет привычки, отмечает\nвыполнение, смотрит\nстатистику (HTTP)", 0, 1.55)
ax.set_xlim(0, 8)
ax.set_ylim(0, 5.6)

# ---------- C4-2: Container ----------
ax = axes[1]
ax.set_title("C4 · Уровень 2: Container", fontsize=13, fontweight="bold", pad=14)
box(ax, 0.3, 4.4, 1.9, 0.8, "Пользователь", "", "user")
box(ax, 0.3, 2.4, 2.4, 1.2, "frontend", "[контейнер: nginx]\nстатика + reverse proxy /api/", "system")
box(ax, 4.6, 4.3, 2.6, 1.2, "db", "[контейнер: PostgreSQL 16]\nтаблицы habits, marks\nvolume db_data", "db")
box(ax, 4.6, 2.4, 2.6, 1.2, "habits-api", "[контейнер: Flask]\nCRUD привычек и отметок", "api")
box(ax, 4.6, 0.5, 2.6, 1.2, "stats-api", "[контейнер: Flask]\nстрики и аналитика", "api")
arrow(ax, 1.25, 4.4, 1.5, 3.6, "HTTP\n(браузер)", -0.55, 0)
arrow(ax, 2.7, 3.2, 4.6, 3.1, "/api/habits*\n(HTTP)", 0, 0.45)
arrow(ax, 2.7, 2.7, 4.6, 1.2, "/api/stats*\n(HTTP)", 0, -0.5)
arrow(ax, 5.9, 3.6, 5.9, 4.3, "SQL\n(TCP 5432)", 0.75, 0)
arrow(ax, 5.9, 1.7, 5.9, 2.4, "GET /api/habits,\nGET /api/habits/{id}/marks\n(HTTP)", 1.45, 0)
ax.set_xlim(0, 8)
ax.set_ylim(0, 5.6)

# ---------- C4-3: Component ----------
ax = axes[2]
ax.set_title("C4 · Уровень 3: Component (внутри habits-api)", fontsize=13, fontweight="bold", pad=14)
box(ax, 0.3, 4.3, 1.9, 0.9, "frontend (nginx)", "", "system")
box(ax, 4.2, 4.1, 3.4, 1.1, "HTTP-маршруты", "[Flask routes]\n/api/habits, /api/habits/{id}/check,\n/api/habits/{id}/marks, /api/health", "api")
box(ax, 4.2, 2.5, 3.4, 1.1, "Бизнес-логика", "валидация, расчёт current_streak,\nагрегация done_today", "api")
box(ax, 4.2, 0.9, 3.4, 1.1, "Слой данных", "[psycopg2]\nSQL-запросы, миграция схемы\n(CREATE TABLE IF NOT EXISTS)", "api")
box(ax, 0.3, 1.0, 2.1, 0.9, "db (PostgreSQL)", "таблицы habits, marks", "db")
arrow(ax, 2.2, 4.7, 4.2, 4.7, "HTTP", 0, 0.28)
arrow(ax, 5.9, 4.1, 5.9, 3.6, "вызовы функций", 1.15, 0)
arrow(ax, 5.9, 2.5, 5.9, 2.0, "SQL", 0.45, 0)
arrow(ax, 4.2, 1.45, 2.4, 1.45, "TCP 5432", 0, 0.28)
ax.set_xlim(0, 8)
ax.set_ylim(0, 5.6)

for a in axes:
    a.axis("off")

plt.tight_layout()
plt.savefig("habit-tracker/docs/architecture.png", dpi=150, bbox_inches="tight",
            facecolor="white")
print("architecture.png сохранён")
