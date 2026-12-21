# Готовность ЛР 2

Пути указаны от корня проекта. Для индивидуального проекта проверку выполняет автор. Внешнее прохождение сценариев фиксируется отдельно.

| Артефакт | Что считать готовым |
|---|---|
| [docs/use-cases/](../../docs/use-cases/) | 5 сценариев с результатом и 1 диаграмма с актёром |
| [docs/roadmap.md](../../docs/roadmap.md) | границы MVP, исключения и этапы 2–6 |
| [docs/glossary.md](../../docs/glossary.md) | определены C4, ERD, API, ADR и эталон |
| [docs/architecture/](../../docs/architecture/) и [aact.config.ts](../../aact.config.ts) | 2 уровня C4, одинаковые tourist и smarttour, aact check возвращает 0 нарушений |
| [docs/adr/](../../docs/adr/) | в каждом файле есть «Цена решения» и конкретный компромисс |
| [frontend/prototype/](../../frontend/prototype/) | index.html и 5 PNG, значения совпадают с UC1–5 |
| [database/](../../database/) | ERD, 3 таблицы, повтор миграции оставляет 3 связи |
| [compose.dev.yml](../../compose.dev.yml) | 2 healthy сервиса, каталог через UI возвращает 3 записи |
| [docs/ai-pipeline.md](../../docs/ai-pipeline.md) | видны вход, фильтрация, выбор, отказ и ошибки |
| [docs/model-candidates.md](../../docs/model-candidates.md) | сравнение вариантов, решение, цена и резерв |
| [docs/experiments/lab2.md](../../docs/experiments/lab2.md) и [lab2.ipynb](../experiments/lab2.ipynb) | совпадают 4 ответа на границах времени |
| [api/openapi.yaml](../../api/openapi.yaml) | POST /recommend, 3 обязательных поля, ответы 200, 422, 503 и примеры |
| [docs/quality/golden-dataset/lab2.json](../../docs/quality/golden-dataset/lab2.json) | 48 уникальных входов, 5 UC, 0 расхождений |
| [docs/quality/test-plan.md](../../docs/quality/test-plan.md) | автоматические уровни CI и ручная приёмка с порогами |
| [docs/quality/threat-model.md](../../docs/quality/threat-model.md) | для каждого входа есть риск и проверка или ограничение |
| Этот документ | каждый результат связан с проверяемым условием |
| Устная приёмка | человек вне проекта прошёл 5 сценариев без уточнений |
