# 🤖 get_ai_picture_bot — Telegram Mini App

Telegram-бот с мини-приложением для просмотра и скачивания файлов с публичной папки Яндекс.Диска.

---

## 📦 Структура проекта

```
get_ai_picture_bot/
├── bot.py              # Telegram-бот (python-telegram-bot)
├── server.py           # Flask API-сервер (проксирует Яндекс.Диск API)
├── requirements.txt    # Зависимости Python
├── Procfile            # Для деплоя на Railway/Render
└── webapp/
    └── index.html      # Mini App (HTML/CSS/JS)
```

---

## 🚀 ПОШАГОВАЯ ИНСТРУКЦИЯ

### Шаг 1. Создание Telegram-бота

1. Откройте Telegram и найдите **@BotFather**
2. Отправьте команду `/newbot`
3. Введите **имя бота**: `AI Picture Bot`
4. Введите **username**: `get_ai_picture_bot`
5. BotFather выдаст вам **токен** вида:
   ```
   1234567890:AAHdqTcvCHZmHjY29_Ye5BlNUA32R2GV1wN
   ```
   ⚠️ Сохраните этот токен — он понадобится в следующих шагах!

---

### Шаг 2. Настройка Mini App в BotFather

1. Отправьте BotFather команду `/newapp`
2. Выберите вашего бота `@get_ai_picture_bot`
3. Введите название приложения: `AI Pictures`
4. Загрузите иконку (640×640 px, опционально)
5. Введите URL вашего веб-приложения (получим на Шаге 4):
   ```
   https://your-domain.com
   ```

---

### Шаг 3. Настройка проекта локально

#### 3.1 Клонирование и установка

```bash
# Создайте папку проекта
mkdir get_ai_picture_bot && cd get_ai_picture_bot

# Скопируйте все файлы из архива в эту папку
# (bot.py, server.py, requirements.txt, Procfile, webapp/index.html)

# Создайте виртуальное окружение
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Установите зависимости
pip install -r requirements.txt
```

#### 3.2 Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
BOT_TOKEN=1234567890:AAHdqTcvCHZmHjY29_Ye5BlNUA32R2GV1wN
WEBAPP_URL=https://your-domain.com
PORT=8080
```

---

### Шаг 4. Деплой веб-приложения (выберите один вариант)

#### Вариант A: Railway (рекомендуется, бесплатно)

1. Зарегистрируйтесь на [railway.app](https://railway.app)
2. Нажмите **New Project → Deploy from GitHub**
3. Подключите ваш GitHub репозиторий
4. В настройках проекта добавьте переменные окружения:
   - `BOT_TOKEN` = ваш токен
   - `WEBAPP_URL` = URL который выдаст Railway (узнаете после деплоя)
5. Railway автоматически определит `Procfile` и запустит оба процесса
6. Скопируйте URL вида `https://xxx.railway.app`

#### Вариант B: Render (бесплатно)

1. Зарегистрируйтесь на [render.com](https://render.com)
2. **New → Web Service** → подключите GitHub
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn server:app`
5. Добавьте Environment Variables: `BOT_TOKEN`, `WEBAPP_URL`
6. Создайте отдельный **Background Worker** для `python bot.py`

#### Вариант C: VPS (полный контроль)

```bash
# На сервере Ubuntu/Debian

# Установка зависимостей
sudo apt update
sudo apt install python3 python3-pip python3-venv nginx certbot -y

# Копируем проект
scp -r get_ai_picture_bot user@your-vps:/home/user/

cd /home/user/get_ai_picture_bot
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Настройка systemd для сервера
sudo tee /etc/systemd/system/aibot-server.service <<EOF
[Unit]
Description=AI Picture Bot Server
After=network.target

[Service]
User=user
WorkingDirectory=/home/user/get_ai_picture_bot
EnvironmentFile=/home/user/get_ai_picture_bot/.env
ExecStart=/home/user/get_ai_picture_bot/venv/bin/gunicorn server:app --bind 0.0.0.0:8080
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Настройка systemd для бота
sudo tee /etc/systemd/system/aibot-bot.service <<EOF
[Unit]
Description=AI Picture Telegram Bot
After=network.target

[Service]
User=user
WorkingDirectory=/home/user/get_ai_picture_bot
EnvironmentFile=/home/user/get_ai_picture_bot/.env
ExecStart=/home/user/get_ai_picture_bot/venv/bin/python bot.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl enable aibot-server aibot-bot
sudo systemctl start aibot-server aibot-bot

# Nginx + SSL (замените your-domain.com)
sudo tee /etc/nginx/sites-available/aibot <<EOF
server {
    listen 80;
    server_name your-domain.com;

    location / {
        root /home/user/get_ai_picture_bot/webapp;
        try_files \$uri \$uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/aibot /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

# SSL сертификат
sudo certbot --nginx -d your-domain.com
```

---

### Шаг 5. Обновление URL в боте

После деплоя замените в `bot.py`:
```python
WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://YOUR-ACTUAL-DOMAIN.com")
```

И в `webapp/index.html` убедитесь что API запросы идут на правильный адрес (по умолчанию `window.location.origin`).

---

### Шаг 6. Тестирование

1. Откройте Telegram → найдите `@get_ai_picture_bot`
2. Отправьте `/start`
3. Нажмите кнопку **"📁 Открыть файлы"**
4. Должно открыться мини-приложение со списком файлов
5. Нажмите на файл → кнопка **"⬇️ Скачать файл"**

---

## 📱 Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Главное меню с кнопкой Mini App |
| `/files` | Список файлов прямо в чате (с кнопками скачивания) |

---

## ⚙️ Как это работает

```
Пользователь
     │
     ▼
Telegram Bot (@get_ai_picture_bot)
     │
     ▼
Mini App (index.html) ──► Flask API (server.py)
                                    │
                                    ▼
                         Яндекс.Диск Public API
                         cloud-api.yandex.net
```

1. Пользователь открывает Mini App через бота
2. Mini App запрашивает `/api/files` у Flask-сервера
3. Flask-сервер обращается к **Яндекс.Диск API** (публичный доступ, токен не нужен)
4. Список файлов отображается в красивом интерфейсе
5. При клике на файл запрашивается `/api/download?path=...`
6. Яндекс.Диск API возвращает временную ссылку на скачивание (действительна 30 мин)

---

## 🔧 Возможные проблемы

**Ошибка "CORS"**
- Убедитесь что `flask-cors` установлен и `CORS(app)` есть в `server.py`

**Mini App не открывается**
- URL должен быть **HTTPS** (не HTTP)
- Проверьте настройки в BotFather `/myapps`

**Файлы не загружаются**
- Проверьте что папка на Яндекс.Диске публична
- Проверьте доступность `https://cloud-api.yandex.net` с вашего сервера

**Бот не отвечает**
- Проверьте правильность BOT_TOKEN
- Проверьте логи: `sudo journalctl -u aibot-bot -f`

---

## 📄 Лицензия

MIT — используйте свободно для личных и коммерческих проектов.
