Лабораторная работа № 5. Мониторинг NGINX на Ubuntu 26.04.

На serverA работают NGINX, nginx-exporter, nginx-log-exporter, Prometheus и Grafana. С clientB отправляем тестовые запросы.

Конфиги лежат в папке serverA, скриншоты и результаты проверки — в verification.

[Запуск тестового трафика с clientB](clientB/README.md)

## Проверка
Prometheus собирает метрики NGINX.
Grafana использует Prometheus как источник данных.
