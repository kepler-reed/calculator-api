# Калькулятор API

REST API на FastAPI: арифметические операции и вычисление выражений.

## Эндпоинты

- `GET  /` — информация об API
- `GET  /docs` — Swagger UI (интерактивная документация)
- `GET  /redoc` — ReDoc (альтернативная документация)
- `GET  /openapi.json` — OpenAPI-схема
- `GET  /ops` — список поддерживаемых операций
- `GET  /healthz` — healthcheck
- `POST /calc` — бинарная операция над двумя числами
- `POST /expr` — вычисление произвольного выражения

## Быстрый старт

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Откройте http://localhost:8000/docs — увидите Swagger UI.

## Использование

### POST /calc — бинарная операция

```bash
curl -X POST http://localhost:8000/calc \
  -H "Content-Type: application/json" \
  -d '{"a": 10, "b": 5, "op": "+"}'
```

Ответ:
```json
{
  "a": 10.0,
  "b": 5.0,
  "op": "+",
  "result": 15.0,
  "expression": "10 + 5"
}
```

Поддерживаемые `op`: `+`, `-`, `*`, `/`, `**` (степень), `%` (остаток от деления).

Примеры:

```bash
# 2 в 8-й степени
curl -X POST http://localhost:8000/calc \
  -H "Content-Type: application/json" \
  -d '{"a": 2, "b": 8, "op": "**"}'
# -> { "result": 256.0, "expression": "2 ** 8", ... }

# Остаток от деления
curl -X POST http://localhost:8000/calc \
  -H "Content-Type: application/json" \
  -d '{"a": 17, "b": 5, "op": "%"}'
# -> { "result": 2.0, "expression": "17 % 5", ... }
```

### POST /expr — произвольное выражение

```bash
curl -X POST http://localhost:8000/expr \
  -H "Content-Type: application/json" \
  -d '{"expression": "(2+3)*4"}'
```

Ответ:
```json
{
  "expression": "(2+3)*4",
  "result": 20.0
}
```

Допустимые символы: `0-9 . + - * / % ( )` и `**` для степени (или `^`, который автоматически конвертируется).

Все выражения парсятся в безопасной песочнице — никаких имён функций или переменных.

### GET /ops — список операций

```bash
curl http://localhost:8000/ops
```

```json
{
  "binary": ["+", "-", "*", "/", "**", "%"],
  "expression_chars": "0-9 . + - * / % ( )"
}
```

## Python-клиент

```python
import httpx

r = httpx.post("https://<your-host>/calc", json={"a": 10, "b": 5, "op": "+"})
print(r.json())
# {'a': 10.0, 'b': 5.0, 'op': '+', 'result': 15.0, 'expression': '10 + 5'}
```

## Деплой

### Railway

1. Создайте новый проект из этого репозитория в [Railway](https://railway.app).
2. Railway подхватит Dockerfile (или railway.json как fallback).
3. После деплоя Railway выдаст публичный URL вида `https://<name>.up.railway.app`.
4. Документация будет доступна по `https://<name>.up.railway.app/docs`.

### Docker

```bash
docker build -t calc-api .
docker run --rm -p 8080:8080 calc-api
```

Откройте http://localhost:8080/docs.

### Render / Fly / любой PaaS

Dockerfile совместим со всеми платформами, поддерживающими контейнерный деплой. Команда запуска: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.

## Стек

- FastAPI — современный веб-фреймворк с автогенерацией OpenAPI.
- Pydantic v2 — валидация входных/выходных моделей.
- uvicorn — ASGI-сервер.

Без базы данных, без внешних зависимостей. Чистый Python.

## Лицензия

MIT.
