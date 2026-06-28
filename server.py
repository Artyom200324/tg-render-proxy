# ============================================================
# TELEGRAM BOT PROXY — Render.com (Python Flask)
# ============================================================
# 100% бесплатно (Free plan), без карты при регистрации.
# Тонкий слой между HF Space и api.telegram.org.
#
# ВАЖНО про Render Free:
#   - сервис засыпает после ~15 минут неактивности
#   - первый запрос после сна занимает ~30-50 сек (cold start)
#   - НО: long polling делает запросы каждые ~25 сек → сервис
#     никогда не успевает уснуть. Бот работает 24/7.
# ============================================================
import os
from flask import Flask, request, Response
import requests

TG_API = "https://api.telegram.org"
app = Flask(__name__)

# Сессия с keep-alive для скорости
session = requests.Session()


@app.route("/", methods=["GET"])
def root():
    return "Telegram Bot Proxy (Render.com) OK\nUsage: /bot<TOKEN>/<method>", 200


@app.route("/<path:subpath>", methods=["GET", "POST", "PUT", "DELETE"])
def proxy(subpath):
    # Защита: пропускаем только запросы к Bot API (/botXXX/) и файлам (/file/botXXX/)
    if not (subpath.startswith("bot") or subpath.startswith("file/bot")):
        return ({"ok": False, "error_code": 400,
                 "description": "Invalid path. Must start with /bot or /file/bot"}, 400)

    # Реконструируем URL Telegram
    qs = ("?" + request.query_string.decode()) if request.query_string else ""
    target = "{}/{}{}".format(TG_API, subpath, qs)

    # Чистые заголовки (удаляем proxy/render-специфичные)
    headers = {}
    for k, v in request.headers.items():
        kl = k.lower()
        if kl in ("host", "connection", "content-length"):
            continue
        if kl.startswith("x-forwarded-") or kl.startswith("x-render-") or kl == "cf-connecting-ip":
            continue
        headers[k] = v

    # Тело запроса — пересылаем как есть
    body = request.get_data() if request.method != "GET" else None

    try:
        # Long-poll getUpdates держится до 30 сек → таймаут с запасом
        r = session.request(
            request.method,
            target,
            headers=headers,
            data=body,
            timeout=60,
            stream=False,
        )
        # Возвращаем ответ Telegram как есть
        excluded = {"content-encoding", "content-length", "transfer-encoding", "connection"}
        resp_headers = [(k, v) for k, v in r.headers.items() if k.lower() not in excluded]
        return Response(r.content, status=r.status_code, headers=resp_headers)
    except requests.exceptions.Timeout:
        return ({"ok": False, "error_code": 504,
                 "description": "Upstream timeout"}, 504)
    except Exception as e:
        return ({"ok": False, "error_code": 502,
                 "description": "Proxy error: {}".format(e)}, 502)


if __name__ == "__main__":
    # Render передаёт порт через PORT env-переменную
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port, threaded=True)
