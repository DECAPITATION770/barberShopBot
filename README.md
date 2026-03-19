# Barbershop Telegram Bot

Telegram-бот для записи в барбершоп с WebApp-интерфейсом.

## Возможности

- **Клиенты**: выбор барбера, услуги, даты и времени (по минутам), бронирование
- **Админ**: управление сотрудниками, услугами, настройка рабочих часов, просмотр записей с номерами
- **Барберы**: уведомления о записях (без номера клиента)

## Требования

- Python 3.9+
- Node.js 18+
- PostgreSQL 14+

## Обычный запуск (разработка)

### 1. Бэкенд

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Отредактируйте .env: BOT_TOKEN, ADMIN_TELEGRAM_ID, DATABASE_URL
python -m run
```

### 2. WebApp (отдельный терминал)

```bash
cd webapp
npm install
npm run dev
```

### 3. База данных

Создайте PostgreSQL и укажите DATABASE_URL в .env. Таблицы создаются автоматически при первом запуске.

### 4. Настройка бота

- Создайте бота через @BotFather
- Укажите URL WebApp в настройках бота (для локальной разработки используйте туннель)
- В .env: `WEBAPP_URL` — URL, по которому открывается WebApp

**WebApp в Telegram показывает пустую страницу, а в браузере работает?**  
Частая причина — ngrok показывает страницу «Visit Site». Решение: используйте **Cloudflare Tunnel** (нет таких ограничений):

```bash
# Установка: brew install cloudflared
cloudflared tunnel --url http://localhost:8001
```

Вы получите HTTPS-URL вида `https://xxx.trycloudflare.com` — укажите его в `WEBAPP_URL`.

## Docker

### Production

```bash
cp .env.example .env
# Заполните .env
docker compose build
docker compose up -d
```

Бот и API: порт 8000. WebApp встроен в API (сервится с того же порта).

### Development

```bash
cp .env.example .env
docker compose -f docker-compose.dev.yml up
```

- Бот + API: http://localhost:8000
- WebApp: http://localhost:5173
- PostgreSQL: localhost:5432

## Переменные окружения

| Переменная | Описание |
|------------|----------|
| BOT_TOKEN | Токен бота от @BotFather |
| ADMIN_TELEGRAM_ID | Telegram ID главного админа |
| DATABASE_URL | PostgreSQL (postgresql+asyncpg://user:pass@host:5432/db) |
| WEBAPP_URL | URL WebApp (HTTPS для production) |
| API_HOST | Хост API (по умолчанию 0.0.0.0) |
| API_PORT | Порт API (по умолчанию 8000) |

## Админ-панель

Отправьте боту `/admin` (только для пользователя с ADMIN_TELEGRAM_ID).

## Сборка WebApp для production

```bash
cd webapp
npm run build
```

Файлы в `webapp/dist/` копируются в Docker-образ при сборке.
