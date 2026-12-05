# Тестовый трафик с client-B

## На server-A

Из корня репозитория установите конфигурацию двух виртуальных хостов.

```bash
sudo install -m 0644 serverA/etc/nginx/conf.d/lab5-traffic.conf /etc/nginx/conf.d/lab5-traffic.conf
sudo nginx -t && sudo systemctl reload nginx
ip -br addr
```

Хосты `site.lab5.test` и `api.lab5.test` слушают порт 80 и пишут в общий `/var/log/nginx/access.log`, который читает nginx-log-exporter.

## На client-B

Укажите IP-адрес server-A, доступный из client-B. Нужен Python 3. Скрипт подключается к указанному IP и передаёт имя виртуального хоста в заголовке `Host`, поэтому DNS и правка `/etc/hosts` не требуются.

```bash
python3 clientB/nginx-traffic.py 192.168.56.10
```

| Виртуальный хост | Запрос | Блок `location` | HTTP | Назначение |
|---|---|---|---:|---|
| `site.lab5.test` | `GET /health` | `= /health` | 200 | Доступность сайта |
| `site.lab5.test` | `GET /start` | `= /start` | 302 | Ответ с редиректом на `/health` |
| `site.lab5.test` | `GET /missing` | `/` | 404 | Отсутствующая страница |
| `api.lab5.test` | `HEAD /ready` | `= /ready` | 200 | Готовность API |
| `api.lab5.test` | `GET /private` | `= /private` | 403 | Отказ в доступе |
| `api.lab5.test` | `GET /maintenance` | `= /maintenance` | 503 | Имитация недоступности API |

Скрипт отправляет шесть запросов последовательно. Журнал `nginx-traffic.log` содержит метод, URL, заголовок `Host`, цель запроса, ожидаемый статус, фактический статус, время ответа и значения `server` и `location` из заголовков Nginx. Коды 403, 404 и 503 считаются успешной проверкой, если совпали с ожиданиями. Любое несовпадение или сетевая ошибка даёт код выхода 1.

Чтобы сопоставить запросы с журналом Nginx на server-A, подставьте значение `запуск=` из последней строки журнала client-B.

```bash
sudo grep -F 'lab5-clientB/<ID запуска>-' /var/log/nginx/access.log
```

В Grafana Explore выберите Prometheus. Через несколько секунд проверьте серии с `{job="nginx-log"}` и `{job="nginx-status"}`.
