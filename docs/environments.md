# Запуск и выпуск

Требуется Linux с Docker Compose v2, доступ к реестрам образов, плагину Grafana и весам Qwen. Локальный запуск без Grafana — docker compose up -d --build --wait. Для staging установи GRAFANA_PASSWORD в окружении и выполни в Bash:

```sh
APP_PORT=8876 DASH_PORT=3300 docker compose -p smarttour-stage -f compose.yml -f compose.monitoring.yml -f compose.staging.yml up -d --build --wait --wait-timeout 480
curl -fsS http://127.0.0.1:8876/health
```

Staging и prod используют общие Dockerfile, compose.yml и compose.monitoring.yml. Имена проектов изолируют тома. На staging порты 8876/3300, дневные лимиты 30 запросов и 4096 токенов. На prod 8766/3000, 100 и 100000 соответственно. На обоих контурах TRACE_CONTENT=0. Вход в Grafana только через loopback или SSH-туннель, пользователь admin, пароль из окружения. Открыть /d/smarttour. Первое скачивание модели может занять несколько минут.

GitHub Actions quality-gates выполняет сборку, проверку Grafana, интеграционные тесты, 10 сценариев входа, 52/52 расчёта до 1 с каждый и минимум 17/18 правильных фраз с реальными трассами. Для изолированного eval-процесса действуют отдельные квоты. В настройках main требуется сделать quality обязательным. workflow не меняет правила репозитория.

Для нового production нужен выделенный Linux-хост с Docker, входом по SSH с ключом для деплоя, curl и HTTPS-прокси на 127.0.0.1:8766. Хост должен обслуживать отдельный домен, не старый Netlify. В ~/smarttour/prod.env с правами 600 задать GRAFANA_PASSWORD и TRACE_CONTENT=0. В GitHub Environment production задать секреты PROD_HOST (user@host), PROD_KEY (приватный ключ), PROD_KNOWN_HOSTS (проверенный ключ хоста), переменную PROD_URL (HTTPS без пути). В git секреты не добавлять.

После push в main deploy.yml повторяет quality, переносит архив проверенного SHA, запускает сборку и проверяет /health. Текущий релиз — ~/smarttour/current. При локальном сбое скрипт пытается вернуть предыдущий. При внешнем сбое проверить прокси и выполнить на сервере `bash ~/smarttour/current/ops/release.sh rollback`. Требуются два выпуска. Том данных сохраняется, перед несовместимой миграцией нужна резервная копия. Первая выкладка и проверка отката ещё не проведены. Сайт ЛР 3 остаётся отдельно.
