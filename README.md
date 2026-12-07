# TaskFlow API

REST API для управления задачами команды на базе FastAPI, PostgreSQL 16, SQLAlchemy 2 и Alembic.

## Запуск проекта

1. Убедитесь, что установлен и запущен Docker Desktop.
2. Запустите сервисы с автоматическим применением миграций:

    docker compose up --build

3. Интерактивная документация Swagger UI будет доступна по адресу: http://localhost:8000/docs

## Примеры запросов (curl)

### 1. Проверка работоспособности (Healthcheck)

    curl -X GET http://localhost:8000/health

### 2. Создание пользователя

    curl -X POST http://localhost:8000/v1/users \
      -H "Content-Type: application/json" \
      -d '{"email": "alice@example.com", "display_name": "Alice", "role": "admin"}'

### 3. Создание проекта

    curl -X POST http://localhost:8000/v1/projects \
      -H "Content-Type: application/json" \
      -d '{"name": "TaskFlow MVP", "description": "Бэкенд сервиса"}'

### 4. Создание и фильтрация задач

    curl -X POST http://localhost:8000/v1/tasks \
      -H "Content-Type: application/json" \
      -d '{"project_id": 1, "assignee_id": 1, "title": "Настроить БД", "priority": "high"}'

    curl -X GET "http://localhost:8000/v1/tasks?project_id=1&status=open"
