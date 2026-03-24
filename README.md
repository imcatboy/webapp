# Telegram Shop Bot

Проект интернет-магазина состоит из трех сервисов:
- Telegram-бот на `Aiogram 3`
- Django Admin + API на `Django`
- WebApp на `React + TypeScript` (Vite), встроенный в Telegram

Весь стек запускается через `docker compose` вместе с `PostgreSQL`, `Redis` и `Nginx`.

## 1) Архитектура

- **Backend (Django + API):** единая точка бизнес-логики, хранит каталог, пользователей, корзины, заказы, FAQ, настройки бота.
- **Telegram-бот (Aiogram):** отдельный сервис, работает с теми же данными через БД и сервисный слой, не смешивается с админкой.
- **WebApp (React):** отдельный фронтенд для каталога/корзины/оформления, общается с backend по API.
- **PostgreSQL:** основное хранилище данных.
- **Redis:** служебный кэш/хранилище для задач бота и фоновых операций.
- **Nginx:** единая внешняя точка входа:
  - проксирует `/api` и `/admin` на Django
  - отдает WebApp
  - раздает `static` и `media`

## 2) Структура проекта

Ключевые директории:

- `bot/` - Telegram-бот (хендлеры, middleware, FSM и т.д.)
- `django_admin/` - Django-конфигурация (settings, urls, API, middleware)
- `core/` - модели, сервисы, админ-классы, миграции
- `web/` - WebApp (React + TypeScript + Vite)
- `nginx/` - конфигурация и Dockerfile для Nginx
- `media/` - пользовательские файлы
- `static/` - статика Django/Web
- `logs/` - логи сервисов

## 3) Требования

Установите:
- `Docker`
- `Docker Compose` (плагин `docker compose`)

Проверка:

```bash
docker --version
docker compose version
```

## 4) Настройка окружения

1. Скопируйте пример конфигурации:

```bash
cp .env.example .env
```

2. Заполните `.env` значениями для вашего окружения.

Минимально важные переменные:
- `DJANGO_SECRET_KEY` - секрет Django
- `DEBUG` - режим отладки (`True/False`)
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` - подключение к PostgreSQL
- `TELEGRAM_BOT_TOKEN` - токен Telegram-бота
- `TECHNICAL_CHAT_ID` - тех/админ чат
- `REDIS_URL` - адрес Redis
- `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS` - доступ к API
- `NGINX_PORT` - внешний порт приложения
- `VITE_API_BASE_URL` - базовый путь API для фронтенда (по умолчанию `/api`)

## 5) Запуск проекта

Поднимите все сервисы одной командой:

```bash
docker compose up --build -d
```

Посмотреть статус:

```bash
docker compose ps
```

Посмотреть логи:

```bash
docker compose logs -f django
docker compose logs -f bot
docker compose logs -f nginx
```

При старте `django` автоматически выполняет:
- миграции `python manage.py migrate --noinput`
- сбор статики `python manage.py collectstatic --noinput`

## 6) Создание суперпользователя (обязательно)

После первого запуска создайте администратора Django:

```bash
docker compose exec django python manage.py createsuperuser
```

Введите `username`, `email` и `password` по запросу.

## 7) Доступ к сервисам

После запуска:
- WebApp: `http://localhost:${NGINX_PORT}` (обычно `http://localhost:80`)
- Django Admin: `http://localhost:${NGINX_PORT}/admin/`
- API: `http://localhost:${NGINX_PORT}/api/`

Если порт в `.env` другой, замените `${NGINX_PORT}` на ваш.

## 8) Локальная разработка без Docker (опционально)

> Рекомендуемый способ запуска - через Docker. Этот раздел только для локальной отладки.

Backend:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

WebApp:

```bash
cd web
npm install
npm run dev
```

Бот:

```bash
python bot/main.py
```

Нужны запущенные PostgreSQL и Redis с параметрами из `.env`.

## 9) Что должно быть настроено после запуска

Через Django Admin:
- создайте обязательные каналы/группы для проверки подписки;
- укажите ID админ-чата;
- заполните каталог, FAQ и другие бизнес-данные.

После этого проверьте:
- `/start` у бота и регистрацию контакта;
- открытие каталога в боте и WebApp;
- корзину и оформление заказа;
- смену статуса заказа и уведомления.
