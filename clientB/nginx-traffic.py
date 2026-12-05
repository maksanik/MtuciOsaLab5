#!/usr/bin/env python3
"""Отправляет тестовые запросы к двум виртуальным хостам server-A."""

import argparse
from contextlib import closing
from http.client import HTTPConnection, HTTPException
from ipaddress import ip_address
import logging
import sys
from time import perf_counter
from uuid import uuid4


SCENARIOS = (
    ("site.lab5.test", "GET", "/health", "/health", 200,
     "Проверка доступности сайта обычным GET-запросом"),
    ("site.lab5.test", "GET", "/start", "/start", 302,
     "Проверка ответа с редиректом на /health"),
    ("site.lab5.test", "GET", "/missing", "/", 404,
     "Запрос отсутствующей страницы для проверки учёта 404"),
    ("api.lab5.test", "HEAD", "/ready", "/ready", 200,
     "Проверка готовности API запросом заголовков"),
    ("api.lab5.test", "GET", "/private", "/private", 403,
     "Проверка штатного отказа доступа к закрытому маршруту"),
    ("api.lab5.test", "GET", "/maintenance", "/maintenance", 503,
     "Имитация недоступности API для проверки учёта 5xx"),
)


def send_request(address, port, headers, scenario):
    server, method, path, location, expected, purpose = scenario
    headers = {"Host": server, **headers}
    logging.info(
        'запрос=%s %s host=%s user_agent=%s connection=%s '
        'server=%s location=%s ожидается=%d цель="%s"',
        method, f"http://{address}:{port}{path}", headers["Host"],
        headers["User-Agent"], headers["Connection"], server, location,
        expected, purpose,
    )
    started = perf_counter()
    try:
        with closing(HTTPConnection(address, port, timeout=5)) as connection:
            connection.request(method, path, headers=headers)
            with connection.getresponse() as response:
                status = response.status
                actual_server = response.getheader("X-Lab5-Server", "-")
                actual_location = response.getheader("X-Lab5-Location", "-")
                redirect = response.getheader("Location", "-")
                response.read(4096)
    except (OSError, HTTPException) as error:
        logging.error("user_agent=%s ошибка=%s", headers["User-Agent"], error)
        return False

    matches = (status, actual_server, actual_location) == (expected, server, location)
    logging.info(
        'user_agent=%s статус=%d server=%s location=%s '
        'заголовок_Location=%s время_мс=%.1f результат=%s',
        headers["User-Agent"], status, actual_server, actual_location, redirect,
        (perf_counter() - started) * 1000, "OK" if matches else "FAIL",
    )
    return matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server_ip", type=ip_address, help="IP-адрес server-A")
    parser.add_argument("--port", type=int, default=80, help="HTTP-порт (по умолчанию 80)")
    parser.add_argument("--log", default="nginx-traffic.log", help="Путь к журналу client-B")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port должен быть в диапазоне 1–65535")

    try:
        log_file = logging.FileHandler(args.log, encoding="utf-8")
    except OSError as error:
        parser.error(f"не удалось открыть журнал: {error}")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(message)s",
        handlers=[logging.StreamHandler(sys.stdout), log_file],
    )

    run_id = uuid4().hex[:12]
    address = str(args.server_ip)
    if args.server_ip.version == 6:
        address = f"[{address}]"
    passed = 0
    for number, scenario in enumerate(SCENARIOS, start=1):
        headers = {"User-Agent": f"lab5-clientB/{run_id}-{number}", "Connection": "close"}
        passed += send_request(address, args.port, headers, scenario)

    logging.info("запуск=%s совпало=%d/%d журнал=%s", run_id, passed, len(SCENARIOS), args.log)
    return 0 if passed == len(SCENARIOS) else 1


if __name__ == "__main__":
    sys.exit(main())
