# Telegram Bot Proxy для Render.com

Минимальный Python-прокси (Flask), который пересылает запросы от HF Space к `api.telegram.org`.

## 🚀 Деплой на Render.com (3 минуты)

### Шаг 1. Создай GitHub-репозиторий
1. Открой https://github.com/new
2. Имя: `tg-render-proxy` (любое)
3. **Public**, без README, без .gitignore
4. **Create repository**
5. Загрузи 3 файла из этой папки `render-proxy/`:
   - `server.py`
   - `requirements.txt`
   - `README.md` (опционально)

(Можно через web UI: «uploading an existing file» → drag&drop файлы → Commit changes.)

### Шаг 2. Render.com
1. https://render.com → **Get Started** → войди через GitHub (карта НЕ нужна)
2. Сверху справа: **+ New → Web Service**
3. Подключи свой GitHub аккаунт если первый раз
4. Найди репо `tg-render-proxy` → **Connect**
5. Заполни форму:
   - **Name**: `tg-proxy` (любое — это станет частью URL)
   - **Region**: Frankfurt или Oregon (любой)
   - **Branch**: main
   - **Runtime**: **Python 3**
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn --workers 2 --threads 4 --timeout 90 --bind 0.0.0.0:$PORT server:app`
   - **Instance Type**: **Free** ($0/мес)
6. **Create Web Service**

Жди 2-3 минуты пока соберётся. Когда увидишь зелёный «Live» — готово.

### Шаг 3. URL и тест

Сверху на странице сервиса увидишь URL вида:
```
https://tg-proxy-XXXX.onrender.com
```

Открой его в браузере → должна показаться надпись:
```
Telegram Bot Proxy (Render.com) OK
```

Проверь работоспособность через curl:
```bash
curl "https://tg-proxy-XXXX.onrender.com/bot<YOUR_TOKEN>/getMe"
```

### Шаг 4. HF Space

Settings → Variables and secrets:
```
TG_BASE_URL = https://tg-proxy-XXXX.onrender.com
```

(удали `TG_BASE_URL_1` если был с прошлых попыток)

## ⚠️ Важно про Render Free

- **750 часов compute/месяц** = одного сервиса хватит на 24/7
- Сервис **засыпает после 15 минут без запросов** (cold start ~30-50 сек)
- НО: твой бот делает long polling каждые **25 секунд** → сервис **никогда не уснёт** пока бот работает
- Если HF Space перезапустится и бот ляжет → следующий getUpdates разбудит прокси за ~40 сек, всё восстановится

## 🔧 Если что-то не работает

1. На странице сервиса в Render → **Logs** → смотри ошибки
2. Если deploy упал на `pip install` → проверь что `requirements.txt` залит правильно
3. Если 502 errors → перезапусти сервис: **Manual Deploy → Deploy latest commit**
