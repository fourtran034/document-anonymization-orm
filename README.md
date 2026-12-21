# ORM и REST API для деперсонификации электронных документов

Учебный проект по дисциплине «Командное проектирование и разработка» (Щетнев М.В., ПИ-123):
- **ЛР №4:** ORM-модели, паттерн «Репозиторий» и миграции Alembic поверх SQLite (ветка `feature/document-anonymization-orm`, влита в `main` через PR №1).
- **ЛР №5:** REST API и бизнес-логика поверх ЛР №4 — слои **схем (`app/schemas`)**, **сервисов (`app/services`)**, **контроллеров (`app/controllers`)** и граф зависимостей **`app/dependencies.py`**.

Проект **не обрабатывает файлы DOCX** и **не хранит персональные данные** — используются только синтетические метаданные (технический идентификатор, SHA-256, статус задания, местоположение, категория, токен замены и булево решение человека).

## Стек

Python 3.11+ (проверено на 3.14.2), FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2.0.44, Alembic 1.17.2, SQLite.

## Архитектура слоёв (ЛР №5)

Цепочка внедрения зависимостей (`app/dependencies.py`):

```text
SessionLocal → Session → Repository → Service → Controller (FastAPI APIRouter)
```

| Слой | Путь | Ответственность |
|---|---|---|
| Контроллеры | `app/controllers/` | HTTP-маршруты, query/path-параметры, коды ответов, передача в сервис |
| Схемы (DTO) | `app/schemas/` | Валидация Pydantic v2 (длина строк, формат SHA-256, `from_attributes=True`) |
| Сервисы | `app/services/` | Бизнес-правила, переходы статусов, Unit of Work (`commit`/`rollback`), доменные исключения |
| Репозитории | `app/repositories/` | SQLAlchemy-запросы, `selectinload` для предотвращения N+1; без `commit()` |
| Модели и БД | `app/models/`, `app/db.py`, `migrations/` | Схема ЛР №4, внешние ключи SQLite (`PRAGMA foreign_keys=ON`), миграция `0001` |

## Основные бизнес-правила

1. Уникальность `documents.reference` (конфликт → `409 Conflict`).
2. Запрет удаления документа при наличии связанных заданий (`409 Conflict`).
3. Жизненный цикл задания: `draft → in_review → completed` (допустим возврат `in_review → draft`). Прямой переход `draft → completed` и изменение завершённого задания запрещены (`409 Conflict`).
4. Автоматический перевод задания из `draft` в `in_review` при фиксации первого решения по кандидату.
5. Запрет завершения задания (`POST /jobs/{id}/complete`), пока есть кандидаты с `approved = null` (`409 Conflict`).

## Установка и запуск

На Windows (PowerShell):

```powershell
py -3 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m alembic upgrade head
.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

После запуска:
- Swagger UI: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`
- Коллекция для Postman: `docs/postman_collection.json`

## Конечные точки

- `GET /health`
- `GET /documents/?with_jobs=false`, `GET /documents/{id}?with_jobs=false`, `POST /documents/`, `PUT /documents/{id}`, `PATCH /documents/{id}`, `DELETE /documents/{id}`
- `GET /jobs/?document_id=&with_candidates=false`, `GET /jobs/{id}?with_candidates=true`, `POST /jobs/`, `PATCH /jobs/{id}/status`, `POST /jobs/{id}/complete`, `DELETE /jobs/{id}`
- `GET /jobs/{job_id}/candidates/`, `POST /jobs/{job_id}/candidates/`, `PATCH /candidates/{candidate_id}/decision`, `DELETE /candidates/{candidate_id}`

## Проверки и тесты

```powershell
.venv\Scripts\python -m alembic check
.venv\Scripts\python -m app.demo
.venv\Scripts\python -m unittest discover -v
```
