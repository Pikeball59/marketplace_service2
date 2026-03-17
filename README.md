# Marketplace Service
FastAPI + PostgreSQL + Docker. JWT-аутентификация, управление пользователями и объявлениями.

## Эндпоинты
**Аутентификация**  
`POST /login` — получить JWT (48ч), 401 при ошибке.
**Пользователи**  
`POST /user` — создать (без токена)  
`GET /user/{id}` — получить (без токена)  
`PATCH /user/{id}` — обновить (владелец/admin)  
`DELETE /user/{id}` — удалить (владелец/admin)
**Объявления**  
`POST /advertisement` — создать (только авторизованный)  
`GET /advertisement/{id}` — получить (без токена)  
`PATCH /advertisement/{id}` — обновить (владелец/admin)  
`DELETE /advertisement/{id}` — удалить (владелец/admin)  
`GET /advertisement` — поиск (без токена): `title`, `description`, `author`, `price_min/max`, `skip`, `limit`

## Права доступа
- **Неавторизованный**: POST /user, GET /user/{id}, GET /advertisement/{id}, GET /advertisement
- **user**: всё выше + свои PATCH/DELETE /user/{id}, POST /advertisement, свои PATCH/DELETE /advertisement/{id}
- **admin**: любые действия (иначе 403)

## Быстрый старт
**Локально**
git clone <url> && cd marketplace_service
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# создайте .env (см. .env) с POSTGRES_* и SECRET_KEY
uvicorn app.main:app --reload
```
Сервер: http://127.0.0.1:8000 | /docs

**Docker**
```bash
docker-compose up --build
```
Сервер: http://localhost:8080

## Примеры
# создать пользователя
curl -X POST http://localhost:8000/user -H "Content-Type: application/json" -d '{"username":"ivan","password":"secret"}'
# войти
curl -X POST http://localhost:8000/login -H "Content-Type: application/json" -d '{"username":"ivan","password":"secret"}'
# создать объявление (с токеном)
curl -X POST http://localhost:8000/advertisement -H "Content-Type: application/json" -H "Authorization: Bearer <token>" -d '{"title":"Велосипед","price":15000}'
```
