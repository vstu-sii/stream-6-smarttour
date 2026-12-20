from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from urllib.parse import parse_qs, urlsplit

from smart_tour import clock, recommend


def render(departure="12:00", deadline="13:00", priority="fast", message=""):
    return f"""<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Смарт Тур</title>
<style>body{{margin:3rem auto;padding:0 1.2rem;max-width:38rem;font:1.1rem system-ui;background:#f2f5ee;color:#153a2b}}label{{display:block;margin:1rem 0}}input,select,button{{font:inherit;padding:.45rem}}button{{background:#206143;color:white;border:0;border-radius:.4rem}}output{{display:block;margin-top:1rem;font-weight:bold}}</style>
<main><h1>Смарт Тур</h1><p>Подбор остановки на обед между точками A и B. Учебный маршрут, 30 минут на обед.</p>
<form action="/recommend" method="get">
<label>Время отправления из A <input type="time" name="departure" value="{escape(departure)}" required></label>
<label>Крайнее время прибытия в B <input type="time" name="deadline" value="{escape(deadline)}" required></label>
<label>Приоритет <select name="priority"><option value="fast">Быстрее добраться</option>
<option value="local" {"selected" if priority == "local" else ""}>Попробовать местную кухню</option></select></label>
<button>Подобрать кафе</button></form>
<output aria-live="polite">{escape(message)}</output></main></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        status = 200
        content_type = "text/html; charset=utf-8"
        if url.path == "/health":
            content, content_type = "ok", "text/plain; charset=utf-8"
        elif url.path == "/":
            content = render()
        elif url.path == "/recommend":
            data = parse_qs(url.query, keep_blank_values=True)
            departure, deadline, priority = (data.get(key, [""])[0] for key in ("departure", "deadline", "priority"))
            try:
                stop = recommend(departure, deadline, priority)
                message = "Кафе по этим условиям нет. Попробуй изменить время отправления или прибытия."
                if stop:
                    message = (
                        f"Кафе «{stop.name}». Обед {clock(stop.lunch_start)}–{clock(stop.lunch_end)}. "
                        f"Прибытие в B в {clock(stop.arrival)}."
                    )
                    if priority == "local" and not stop.local:
                        message += " Местная кухня по этому расписанию недоступна."
            except ValueError as error:
                status, message = 400, str(error)
            content = render(departure, deadline, priority, message)
        else:
            status, content = 404, "Страница не найдена."
        body = content.encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer((os.getenv("SMART_HOST", "127.0.0.1"), 8766), Handler) as server:
        print("Smart Tour: http://127.0.0.1:8766", flush=True)
        server.serve_forever()