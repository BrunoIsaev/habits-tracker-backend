# Habits Tracker (backend)

API трекера привычек: пользователи, привычки, расписание и напоминания в Telegram.

## Стек

- Django + Django REST Framework
- PostgreSQL, Redis
- Celery (worker + beat) — фоновые задачи и напоминания
- Gunicorn + Nginx
- Docker Compose
- GitHub Actions (CI/CD)

## Запуск локально

1. Создать файл .env в корне проекта:

DEBUG=False
SECRET_KEY=dev-key-change-in-prod
ALLOWED_HOSTS=*
DB_ENGINE=django.db.backends.postgresql
DB_NAME=habits
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=db
DB_PORT=5432
REDIS_URL=redis://redis:6379/0
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=

2. Поднять контейнеры: docker compose up -d --build

Приложение доступно на http://localhost/api/habits/
Без токена эндпоинт вернёт 401 — это нормально, он требует авторизации.

## Тесты

docker compose exec django python manage.py test

В CI тесты запускаются автоматически на каждый пуш.

## CI/CD

Пайплайн .github/workflows/ci.yml, три этапа: test, build, deploy.
Деплой выполняется self-hosted раннером на самом сервере: прямой SSH с раннеров GitHub до сервера недоступен по сети.
После деплоя nginx перезапускается автоматически.

## Развёрнутый сервер

http://51.250.84.178 — обновляется автоматически при пуше в ветку homework.
