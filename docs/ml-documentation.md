# Как повторить проверку SmartTour

## Запуск релиза

Код для измерений находится на теге v0.5.0. Файлы отчётов добавлены в ветку после прогона. Из чистого клона репозитория выполнить команды ниже. Потребуются Git, Docker Compose v2 и доступ к реестрам образов и Hugging Face при первом запуске.

```sh
git fetch origin tag v0.5.0
git worktree add --detach ../smarttour-check v0.5.0
cd ../smarttour-check
git rev-parse HEAD
docker compose up -d --build --wait --wait-timeout 480
docker compose exec -T app python -m unittest discover -s tests -v
docker compose exec -T app python -m tests.evals.run --llm
docker compose exec -T app python -m tests.evals.ablation
docker compose exec -T app python -m tests.evals.cost
docker compose exec -T app python -m tests.evals.failures
docker compose exec -T app python -m tests.evals.security after
docker compose exec -T app python -m tests.evals.load
docker compose cp app:/app/docs/experiments/results/lab5 ./results
```

Ожидаемый HEAD — f1e6e345953b860e807143b41c94b97c9925508d. Открыть [форму](http://127.0.0.1:8766/) или [задания](http://127.0.0.1:8766/trial). Для проверки браузера на хосте установить Node.js 24 и выполнить следующие команды.

```sh
npm install --no-save playwright-core@1.56.1
npx playwright-core install chromium --only-shell
node tests/evals/e2e.cjs
node tests/evals/trial.cjs
docker compose down
```

Для локального запуска без Docker установить Python 3.14, выполнить `python -m pip install -r requirements.lock`. Файл весов можно получить командой `python -c "from pathlib import Path; from ops.fetch_model import fetch; fetch(Path('qwen.gguf'))"`. Хранить веса вне Git. Запустить llama.cpp и указать переменную LLM_URL процессу приложения и каждому тесту с моделью.

```powershell
llama-server -m qwen.gguf --alias qwen2.5-0.5b -c 2048 -np 1 -t 4 --host 127.0.0.1 --port 18945
# В другом окне PowerShell
$env:LLM_URL="http://127.0.0.1:18945/v1/chat/completions"
python -m tests.evals.run --llm
python -m backend.routers.ai
```

Остальные команды Python выполняются аналогично, без префикса docker compose exec. Выгрузки попадут в docs/experiments/results/lab5. После сохранения load.json и cost.json вместе с остальными файлами команда `node tests/evals/report.cjs` пересобирает снимок сводки. Для пересчёта таблиц открыть [ноутбук в ветке отчёта](experiments/lab5.ipynb).

## Что зафиксировано

[Compose](../compose.yml) использует образы Python и llama.cpp по digest. В [загрузчике](../ops/fetch_model.py) заданы ревизия 9217f5db79a29953eb74d5343926648285ec7e67 и SHA-256 файла Qwen2.5-0.5B-Instruct Q4_K_M. При несовпадении контрольной суммы загрузка прерывается. Все 13 Python-зависимостей закреплены в [requirements.lock](../requirements.lock). Для локальных измерений использовался CPU и один слот llama.cpp. Контейнер и локальная сборка движка могут дать разную латентность.

## От текста к маршруту

Вместо генерации названий кафе модель определяет один признак. В POST /parse передаётся поле text длиной до 200 символов. Сначала идут два времени ЧЧ:ММ. Модель получает [промпт A](../ml/prompts_v2/A.txt) и исходную фразу. [Промпт B](../ml/prompts_v2/B.txt) оставлен для сравнения. Параметры генерации — температура 0, seed 42, ответ до 32 токенов, контекст 2048. Строгая схема допускает только priority со значением fast, local или unknown. Неопределённость требует ручного ввода. Приложение уточняет случаи отрицания и срочности.

Кэш хранит до 128 результатов разбора в памяти процесса. По умолчанию дневной лимит на клиента — 100 запросов и 100 000 резервируемых токенов. На новую фразу резервируется 4096. При превышении резерва работают [правила](../ml/models/offline.py). Лимит запросов возвращает 429. Прямого доступа модели к сети, SQL и сохранению выбора нет.

После подтверждения POST /recommend принимает ровно departure, deadline, priority. Приложение вызывает [lookup](../ml/tools/schedule.py) с правом schedule.read. В ответе — остановка с расписанием либо пустой результат. Если доступных вариантов нет, API возвращает empty. Ошибки ввода дают 422, отказ инструмента — 503. В SQLite попадает результат подтверждённого запроса. Поиск по документам не используется.

Трасса связывается с запросом по X-Request-ID. Содержимое сообщений скрыто по умолчанию, тест включает его только для учебного набора в отдельной базе. [Сбои и таймауты](failure-scenarios.md) · [метрики](ml-final-metrics.md) · [ограничения](quality/final-quality-report.md).
