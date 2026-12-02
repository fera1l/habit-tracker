# Трекер привычек (Habit Tracker)

Итоговый проект: многоконтейнерное веб-приложение на Docker Compose.

## Идея и сценарий

**Трекер привычек** помогает формировать полезные привычки: пользователь
добавляет привычки («20 отжиманий», «читать 30 минут»), каждый день отмечает
выполнение, а система считает серии (стрики) и статистику дисциплины.

Минимальный пользовательский сценарий:

1. Пользователь открывает сайт и добавляет привычку.
2. Нажимает «Сделано!» — отметка сохраняется в PostgreSQL.
3. Видит текущую серию (стрик) у привычки и общую статистику.
4. Закрывает и перезапускает приложение — данные на месте (volume `db_data`).

## Архитектура

Схемы C4 (Context / Container / Component): [docs/architecture.png](docs/architecture.png),
редактируемый файл — [docs/architecture.drawio](docs/architecture.drawio).

```
браузер ──► frontend (nginx) ──/api/habits*──► habits-api (Flask) ──► db (PostgreSQL)
                     │
                     └──/api/stats*──► stats-api (Flask) ──HTTP──► habits-api
```

## Сервисы и технологии

| Сервис | Папка | Ответственность | API | Технологии |
|---|---|---|---|---|
| `frontend` | [frontend/](frontend/) | Отдаёт сайт, проксирует запросы к API | HTTP :80 | nginx 1.27, HTML/CSS/JS |
| `habits-api` | [habits-api/](habits-api/) | CRUD привычек и отметок, хранение в PostgreSQL | `/api/habits`, `/api/habits/{id}/check`, `/api/habits/{id}/marks`, `/api/health` | Python 3.12, Flask, psycopg2 |
| `stats-api` | [stats-api/](stats-api/) | Аналитика: стрики, % выполнения за неделю; получает данные из habits-api по HTTP | `/api/stats`, `/api/health` | Python 3.12, Flask, requests |
| `db` | образ `postgres:16-alpine` | База данных | TCP :5432 (только внутри сети) | PostgreSQL 16 |

Взаимодействие сервисов: **синхронное, по HTTP** (REST/JSON) внутри
docker-сети `ht_net`; `habits-api` ↔ `db` — протокол PostgreSQL (TCP 5432).

Данные сохраняются между перезапусками в volume **`db_data`**
(монтируется в `/var/lib/postgresql/data`).

## Запуск

```bash
git clone <ссылка-на-репозиторий>
cd habit-tracker
docker compose up -d --build
```

Открыть в браузере: **http://localhost**

Проверить состояние:

```bash
docker compose ps       # 4 контейнера Up (db — healthy)
docker compose logs -f  # логи всех сервисов
```

## Проверка работы (минимальный сценарий)

Примеры запросов — в [docs/curl_examples.md](docs/curl_examples.md). Кратко:

```bash
# 1. Создать привычку
curl -X POST http://localhost/api/habits \
  -H "Content-Type: application/json" \
  -d '{"name": "20 отжиманий"}'

# 2. Список привычек
curl http://localhost/api/habits

# 3. Отметить выполнение сегодня
curl -X POST http://localhost/api/habits/1/check \
  -H "Content-Type: application/json" -d '{}'

# 4. Статистика (stats-api дёргает habits-api по HTTP)
curl http://localhost/api/stats

# 5. Данные переживают перезапуск:
docker compose down && docker compose up -d
curl http://localhost/api/habits   # привычка и отметка на месте
```

## Структура репозитория

```
habit-tracker/
├── docker-compose.yml          # все сервисы, сеть, environment, volumes
├── README.md
├── docs/
│   ├── architecture.drawio     # схема C4 (редактируемый формат)
│   ├── architecture.png        # экспорт схемы
│   └── curl_examples.md        # примеры запросов к API
├── frontend/                   # nginx + статика (свой Dockerfile)
│   ├── Dockerfile
│   ├── nginx.conf
│   └── site/
├── habits-api/                 # Flask + PostgreSQL (свой Dockerfile)
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app.py
└── stats-api/                  # Flask, HTTP-клиент habits-api (свой Dockerfile)
    ├── Dockerfile
    ├── requirements.txt
    └── app.py
```
