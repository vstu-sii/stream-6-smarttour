# SmartTour · ЛР 6 · Demo Day

[Открыть публичное демо](https://smarttour-volga.netlify.app/) · [PDF, 12 слайдов](docs/demo/presentation.pdf) · [PowerPoint с заметками](docs/demo/presentation.pptx) · [Видео, 2:16](docs/demo/video-link.md) · [Выступление на 9 минут](docs/demo/scenario.md)

Тег **v0.6.0-demo**, база PR — lab5-ai-testing. [Клиент Netlify](demo-netlify/) взят из опубликованного архива. При проверке 29.12.2026 HTML совпал с сайтом с учётом панели хостинга. Проксируемый API развёрнут отдельно. Удалённая версия использует ключевые слова и расширенные часы. Локальная сборка с Qwen и дневным каталогом проверяется отдельно. Новая выкладка тега на Netlify не подтверждена.

Проект выполнен индивидуально. В одном PR собраны материалы по четырём ролям.

|Роль|Материалы|
|---|---|
|Продукт|[Сценарий](docs/demo/scenario.md) · [Таймер для скачивания](docs/demo/timer.html) · [Вопросы и блок доверия](docs/demo/trust-block.md)|
|Модель|[Объяснение](docs/demo/ai-block.md) · [Кейсы](docs/demo/ai-cases.md) · [Протокол](docs/demo-run.md) · [Ноутбук](docs/demo-run.ipynb)|
|Качество и безопасность|[План Б](docs/demo/plan-b.md) · [Проверка защиты](docs/demo/redteam-check.md) · [Тест модели](tests/evals/demo_day.py)|
|Выкатка|[План Б](docs/demo/plan-b.md) · [Сброс одной командой](scripts/demo-seed/README.md) · [Два прохода сайта](tests/evals/stage.cjs) · [Проверки GitHub](https://github.com/vstu-sii/stream-6-smarttour/actions)|

**Регламент заморозки.** Не менять публикацию с момента объявления фриза минимум за 24 часа до показа и до конца выступления. Зафиксировать время объявления и показа, сверить клиент с тегом, проверить Actions, открыть дашборд и видео. Дата выступления и фактический интервал пока не подтверждены. Две устные репетиции и Q&A фиксирует докладчица.

## Архив · ЛР 5 · Тестирование и метрики

Тег `v0.5.0` фиксирует код проверки. Ветка `lab5-ai-testing` содержит также протоколы и отчёты. Локально прошли 52 проверки маршрута, 18 проверок фраз и 13 проверок защиты. [Два участника](docs/north-star.md) решили по 2 из 5 заданий при цели 4/5. Все ответы получены в пределах 120 секунд. Публичная демонстрация ниже работает на версии ЛР 3.

|Раздел|Материалы|
|---|---|
|Проверка продукта|[Приёмка и план](docs/acceptance.md) · [North Star](docs/north-star.md) · [Сценарий показа](docs/demo-narrative.md) · [Слайды](docs/SmartTour-Lab5.pdf)|
|Модель|[Метрики](docs/ml-final-metrics.md) · [Вклад правил](docs/experiments/lab5.md) · [Ноутбук](docs/experiments/lab5.ipynb) · [Запуск релиза](docs/ml-documentation.md)|
|Надёжность|[Нагрузка](docs/load-testing.md) · [Отказы](docs/failure-scenarios.md) · [Доступность сайта](docs/reliability.md)|
|Качество|[Итоги](docs/quality/final-quality-report.md) · [Защита](docs/quality/final-security-report.md) · [Материалы для демо](docs/quality/trust-facts.md) · [Выгрузки](docs/experiments/results/lab5/)|

Для запуска из корня проекта выполнить `docker compose up -d --build --wait --wait-timeout 480`, затем открыть [подбор](http://127.0.0.1:8766/) или [тест из пяти заданий](http://127.0.0.1:8766/trial). При первом старте загружаются веса модели.

## ЛР 4 · Инфраструктура

[Стенды, CI, выпуск и откат](docs/environments.md) · [Grafana](monitoring/README.md) · [A/B](docs/experiments/lab4.md) · [Стоимость](docs/ml-cost.md) · [Защита](docs/quality/security-report-2.md) · [Требования v3](docs/prd.md) · [Объём](docs/mvp-scope.md) · [Burndown](docs/burndown.md) · [Приёмка](docs/acceptance-lab4.md).

Локальный прогон 28.12.2026 с Qwen и SQLite: 52/52, 18/18, 10/10 отклонённых тестовых фраз. Выгрузки в docs/experiments/results/lab4-*.json. Публичный сайт ниже относится к предыдущей работе. Выпуск четвёртой версии требует настройки production.

## SmartTour · ЛР 3 · Прототипирование MVP

SmartTour помогает выбрать заведение по пути из А в Б в Волгограде и успеть к заданному времени. Обе версии используют учебные данные, но каталоги, часы работы и правила расчёта различаются.

## [Открыть веб-версию SmartTour на Netlify](https://smarttour-volga.netlify.app/)

1. Раскрой «Заполнить по фразе» и нажми «Заполнить поля». Проверь выход в 18:00, срок 19:00 и приоритет «Местная кухня».
2. Оставь 30 минут и бюджет «Без ограничения». Нажми «Найти место». Ожидается «Местная кухня» за 650 ₽, прибытие в 18:57, запас 3 минуты.
3. Выбери «До 500 ₽» и повтори поиск. Подойдёт «Быстрое кафе» за 350 ₽ с прибытием в 18:41.

| Возможность | Веб-версия на Netlify | Docker в этом репозитории |
|---|---|---|
| Условия | Визит от 15 до 90 минут, выбор бюджета, ожидание открытия до 15 минут | Обед 30 минут, без бюджета и ожидания открытия |
| Результат | Рекомендация, ориентировочная цена и другие подходящие места | Одна рекомендация с объяснением выбора |
| Разбор фразы | Ключевые слова | Локальная Qwen через llama.cpp и дополнительные правила |
| Обработка запросов | API сайта, при сбое расчёт в браузере без записи в базу | Python API, SQLite и трассировка OpenTelemetry |

Метрики Qwen и результаты автоматических проверок относятся к коду репозитория. [Проверка сайта и ограничения](docs/agent-workflow.md#развёртывание).

## Запуск Docker-версии

В корне репозитория с работающим Docker Compose v2 выполни:

```sh
docker compose up -d --build --wait --wait-timeout 360
```

Открой http://127.0.0.1:8766/ . При первом запуске нужны интернет и место под образы и веса Qwen (~491 МБ). Статус — `docker compose ps`, журнал загрузки — `docker compose logs llm`. При задержке загрузки обычная форма доступна после старта app. Остановка без удаления данных — `docker compose down`.

1. Оставь время 12:00–13:00 и выбери скорость. Ожидается «Обед» с прибытием в 12:50.
2. Раскрой «Заполнить по фразе», используй пример, проверь поля и нажми «Подобрать кафе». Для местной кухни ожидается 12:57.
3. Измени срок на 12:55. Появится замена. При сроке 12:45 подходящих кафе нет.

[Снимок экрана](docs/experiments/results/prototype.png) · [Сценарии](docs/use-cases/lab3.md) · [Метрики](docs/experiments/lab3.md) · [Ошибки](docs/quality/eval-report-1.md) · [План](docs/iteration-notes.md).

## Как устроена Docker-версия

frontend/index.html отправляет HTTP-запросы в backend/routers/ai.py. Время берётся из двух отметок ЧЧ:ММ в порядке выхода и срока. В /parse локальная Qwen предлагает приоритет. В /recommend модуль ml/models/baseline.py читает каталог SQLite через backend/models/store.py и применяет правила smart_tour.py. SQL-миграции database/schema.sql и migrations/002.sql применяются при старте. Результаты и трассы хранятся в томе state в разных таблицах. Сеть не нужна для самого расчёта. [Заглушка ЛР 1](https://courageous-torte-fbeda5.netlify.app/) показывает только описание.

## Проверки

```sh
docker compose exec -T app python -m tests.evals.run --llm
docker compose exec -T app python -m ml.tracing.dashboard /tmp/traces.html
docker compose cp app:/tmp/traces.html ./traces.html
```

Для просмотра журнала сначала сделай запрос через браузер. Открой traces.html локально. По умолчанию текст скрыт. Если работаешь только с учебными примерами, можно скопировать .env.example в .env, установить TRACE_CONTENT=1 и повторно выполнить команду запуска. Не включай сохранение текста на публичном сайте. Evals изолированы во временной БД. [Примеры их трасс](docs/experiments/results/phrases.json).

Без Docker в Python 3.14 установи зависимости `python -m pip install -r requirements.txt` и запусти `python -m backend.routers.ai`. Обычная форма работает без модели. Для текста укажи LLM_URL, полный URL совместимого локального /v1/chat/completions. Тесты — `python -m unittest discover -s tests -v` и `python -m tests.evals.run`. Старые start.cmd и compose.dev.yml относятся к ЛР 1 и 2 соответственно.
