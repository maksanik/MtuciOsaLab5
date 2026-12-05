Лабораторная работа № 5. Мониторинг NGINX на Ubuntu 26.04.

На serverA работают NGINX, nginx-exporter, nginx-log-exporter, Prometheus и Grafana. С clientB отправляем тестовые запросы.

Конфиги лежат в папке serverA, скриншоты и результаты проверки — в verification.

[Запуск тестового трафика с clientB](clientB/README.md)

## Проверка
Prometheus собирает метрики NGINX.
Grafana использует Prometheus как источник данных.

Проверка с clientB (нужны Bash и curl):

```bash
bash clientB/check-nginx.sh http://192.168.1.10
```

Замените адрес на IP serverA. Скрипт отправляет два GET-запроса: `/` (ожидается 200)
и `/lab5-missing-page` (ожидается 404). Выводит цель запроса, время UTC,
HTTP-код и длительность ответа. Код завершения — 0 при ожидаемых ответах,
1 при ошибке соединения или неожиданном HTTP-коде, 2 при неверном числе аргументов.
