# Сервис объявлений (Marketplace Service)

Сервис для создания, просмотра, обновления, удаления и поиска объявлений о купле-продаже. 
Реализован на FastAPI с использованием PostgreSQL и Docker.

## Функциональность

- Создание объявления: `POST /listing`
- Получение объявления по ID: `GET /listing/{id}`
- Обновление объявления: `PATCH /listing/{id}`
- Удаление объявления: `DELETE /listing/{id}`
- Поиск объявлений с фильтрацией: `GET /listing?title=...&price_min=...&price_max=...&author=...&skip=...&limit=...`

### Поля объявления

| Поле           | Тип      | Обязательное | Описание                      |
|----------------|----------|--------------|-------------------------------|
| title          | string   | да           | Заголовок объявления          |
| description    | string   | нет          | Описание                      |
| price          | float    | да           | Цена                          |
| author         | string   | да           | Автор объявления              |
| created_at     | datetime | авто         | Дата создания (устанавливается автоматически) |

## Технологии

- Python 3.11
- FastAPI — веб-фреймворк
- SQLAlchemy 2.0 (асинхронный) — ORM
- PostgreSQL — база данных
- Docker / Docker Compose — контейнеризация
- Pydantic v2 — валидация данных

## Запуск проекта

### Локальный запуск (без Docker)

1. Клонируйте репозиторий:
git clone <url>
cd marketplace_service
   
2. Создайте и активируйте виртуальное окружение:
python -m venv .venv
source .venv/bin/activate      # Linux/Mac
.venv\Scripts\activate         # Windows
   
3. Установите зависимости:
pip install -r requirements.txt
   
4. Создайте файл `.env` на основе .env.example и отредактируйте параметры подключения к PostgreSQL:
POSTGRES_USER=my_user
POSTGRES_PASSWORD=my_password
POSTGRES_DB=marketplace_db
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
   
5. Убедитесь, что PostgreSQL запущен и база данных существует. При необходимости создайте пользователя и базу:
CREATE USER my_user WITH PASSWORD 'my_password';
CREATE DATABASE marketplace_db OWNER my_user;
   
6. Запустите сервер:
uvicorn app.main:app --reload
   
Сервер будет доступен по адресу http://127.0.0.1:8000. Документация Swagger — http://127.0.0.1:8000/docs.

### Запуск через Docker

1. Убедитесь, что Docker и Docker Compose установлены.

2. Создайте файл `.env` на основе .env.example. Для Docker укажите POSTGRES_HOST=db (имя сервиса в compose):
POSTGRES_USER=my_user
POSTGRES_PASSWORD=my_password
POSTGRES_DB=marketplace_db
POSTGRES_HOST=db
POSTGRES_PORT=5432
   
3. Запустите контейнеры:
docker-compose up --build
   
Приложение будет доступно по адресу http://localhost:8080. Документация — http://localhost:8080/docs.

## Примеры запросов

### Создание объявления
curl -X POST "http://localhost:8000/listing" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Продам велосипед",
    "description": "Спортивный, почти новый",
    "price": 15000.5,
    "author": "Иван Петров"
  }'

### Получение объявления по ID
curl "http://localhost:8000/listing/1"

### Обновление объявления
curl -X PATCH "http://localhost:8000/listing/1" \
  -H "Content-Type: application/json" \
  -d '{"price": 14000}'

### Удаление объявления
curl -X DELETE "http://localhost:8000/listing/1"

### Поиск объявлений
curl "http://localhost:8000/listing?title=велосипед&price_min=10000&price_max=20000"

```
## Структура проекта
marketplace_service/
├── app/
│   ├── __init__.py
│   ├── main.py           # основной файл FastAPI, эндпоинты
│   ├── config.py         # загрузка конфигурации из .env
│   ├── database.py       # настройка SQLAlchemy, engine, Base
│   ├── dependencies.py   # зависимости (get_db_session)
│   ├── lifespan.py       # создание таблиц при старте
│   ├── models.py         # SQLAlchemy модели
│   ├── schemas.py        # Pydantic схемы
│   └── services.py       # CRUD операции
├── .env.example          # пример переменных окружения
├── .gitignore
├── docker-compose.yml    # запуск приложения и PostgreSQL
├── Dockerfile
└── requirements.txt      # зависимости Python
```

