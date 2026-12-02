# Примеры запросов к API (минимальный сценарий)

Все запросы идут через nginx (порт 80). nginx маршрутизирует:
`/api/habits*` → habits-api, `/api/stats*` → stats-api.

## 1. Проверка живости сервисов

```bash
curl http://localhost/api/health
# habits-api:  {"status":"ok","service":"habits-api"}

curl http://localhost/api/stats
# stats-api отвечает сводкой (сервис жив и видит habits-api)
```

## 2. Создать привычки

```bash
curl -X POST http://localhost/api/habits \
  -H "Content-Type: application/json" \
  -d '{"name": "20 отжиманий", "description": "каждое утро"}'

curl -X POST http://localhost/api/habits \
  -H "Content-Type: application/json" \
  -d '{"name": "Читать 30 минут"}'
```

## 3. Список привычек

```bash
curl http://localhost/api/habits
# [{"id":1,"name":"20 отжиманий","done_today":false,"current_streak":0,...}, ...]
```

## 4. Отметить выполнение

```bash
# сегодняшняя отметка
curl -X POST http://localhost/api/habits/1/check \
  -H "Content-Type: application/json" -d '{}'

# отметка за конкретный день (для накрутки стрика в демо)
curl -X POST http://localhost/api/habits/1/check \
  -H "Content-Type: application/json" -d '{"day": "2026-12-01"}'
curl -X POST http://localhost/api/habits/1/check \
  -H "Content-Type: application/json" -d '{"day": "2026-11-30"}'
```

## 5. Статистика (взаимодействие сервисов)

```bash
curl http://localhost/api/stats
# stats-api сам ходит в habits-api по HTTP и считает:
# {"total_habits":2, "total_marks":3, "done_today":1,
#  "per_habit":[{"name":"20 отжиманий","current_streak":3,"best_streak":3,
#                "week_completion_pct":43,...}]}
```

## 6. Снять отметку / удалить привычку

```bash
curl -X DELETE http://localhost/api/habits/1/check/today
curl -X DELETE http://localhost/api/habits/2
```

## 7. Проверка сохранности данных

```bash
docker compose down
docker compose up -d
curl http://localhost/api/habits
# данные на месте — volume db_data сохранил базу между перезапусками
```
