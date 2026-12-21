# SmartTour · ЛР 3 · Прототипирование MVP

Турист выбирает кафе между точками А и Б. Дорога в обе стороны разная, обед занимает 30 минут. Три заведения и времена переходов вымышлены. Город демонстрации — Волгоград.

## [Открыть публичный прототип SmartTour](https://smarttour-volga-lunch.robustpesto513.chatgpt.site)

Выбери выход в 12:00, срок 13:00 и местную кухню. Ожидается прибытие в 12:57 с запасом 3 минуты.

Веб-версия использует JavaScript API, правила подбора и базу D1 (SQLite). Фразы разбираются по ключевым словам. Для проверки Qwen и трассировки запусти полную версию через Docker.

## Запуск

В корне репозитория с работающим Docker Compose v2 выполни:

```sh
docker compose up -d --build --wait --wait-timeout 360
```

Открой http://127.0.0.1:8766/ . При первом запуске нужны интернет и место под образы и веса Qwen (~491 МБ). Статус — `docker compose ps`, журнал загрузки — `docker compose logs llm`. При задержке загрузки обычная форма доступна после старта app. Остановка без удаления данных — `docker compose down`.

1. Оставь время 12:00–13:00 и выбери скорость. Ожидается «Обед» с прибытием в 12:50.
2. Раскрой «Заполнить по фразе», используй пример, проверь поля и нажми «Подобрать кафе». Для местной кухни ожидается 12:57.
3. Измени срок на 12:55. Появится замена. При сроке 12:45 подходящих кафе нет.

[Снимок экрана](docs/experiments/results/prototype.png) · [Сценарии](docs/use-cases/lab3.md) · [Метрики](docs/experiments/lab3.md) · [Ошибки](docs/quality/eval-report-1.md) · [План](docs/iteration-notes.md).

## Как устроено

frontend/index.html отправляет HTTP-запросы в backend/routers/ai.py. Время берётся из двух отметок ЧЧ:ММ в порядке выхода и срока. В /parse локальная Qwen предлагает приоритет. В /recommend модуль ml/models/baseline.py читает каталог SQLite через backend/models/store.py и применяет правила smart_tour.py. SQL-миграции database/schema.sql и migrations/002.sql применяются при старте. Результаты и трассы хранятся в томе state в разных таблицах. Сеть не нужна для самого расчёта. [Заглушка ЛР 1](https://courageous-torte-fbeda5.netlify.app/) показывает только описание.

## Проверки

```sh
docker compose exec -T app python -m tests.evals.run --llm
docker compose exec -T app python -m ml.tracing.dashboard /tmp/traces.html
docker compose cp app:/tmp/traces.html ./traces.html
```

Для просмотра журнала сначала сделай запрос через браузер. Открой traces.html локально. По умолчанию текст скрыт. Если работаешь только с учебными примерами, можно скопировать .env.example в .env, установить TRACE_CONTENT=1 и повторно выполнить команду запуска. Не включай сохранение текста на публичном сайте. Evals изолированы во временной БД. [Примеры их трасс](docs/experiments/results/phrases.json).

Без Docker в Python 3.14 установи зависимости `python -m pip install -r requirements.txt` и запусти `python -m backend.routers.ai`. Обычная форма работает без модели. Для текста укажи LLM_URL, полный URL совместимого локального /v1/chat/completions. Тесты — `python -m unittest discover -s tests -v` и `python -m tests.evals.run`. Старые start.cmd и compose.dev.yml относятся к ЛР 1 и 2 соответственно.
