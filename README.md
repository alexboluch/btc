# Crypto Block Tracker

Сервіс для моніторингу та зберігання номерів останніх блоків BTC та ETH. Побудований на базі FastAPI (для API та фонових завдань) та Django (адмін-панель та ORM).

## Конфігурація (.env)

Створіть файл `.env` у кореневій папці проекту(як приклад):

```env
# Database
POSTGRES_DB=app_db
POSTGRES_USER=postgres_user
POSTGRES_PASSWORD=postgres_password
DATABASE_URL=postgres://postgres_user:postgres_password@db:5432/app_db

# Django Settings
SECRET_KEY=django-insecure-69$5%t91rll5u2wri(&wvh3_(!d9s@ajwvka@s8*-d94112e4!
AU_SECRET_KEY=v3O-8fN_S_pY8mK1Lq_A9x9vO-B-mYv7H-Vf7M9y2D4fG6h8J0k2L4n6P8r0T2v4

# Авто-створення адміна
DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_EMAIL=admin@example.com
DJANGO_SUPERUSER_PASSWORD=admin

COIN_MARKET_CAP_KEY = апі_ключ
```
## Запуск проекту

Весь процес розгортання повністю автоматизовано. При запуску система самостійно виконує міграції бази даних, створює необхідні таблиці та ініціалізує суперкористувача.

```bash
docker-compose up --build
```

## Доступ до сервісів
Після успішного запуску сервіси будуть доступні за наступними адресами:

http://localhost/admin/ - Панель керування

http://localhost:8080/docs - Інтерактивна документація FastAPI


