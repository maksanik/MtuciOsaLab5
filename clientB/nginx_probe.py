#!/usr/bin/env python3
"""Small, rate-limited NGINX lab probe for clientB.

Examples:
  python3 nginx_probe.py http://10.0.2.15 --host nginx.lab --mode mixed
  python3 nginx_probe.py http://10.0.2.15 --mode missing --count 5

Events are printed and appended to nginx-probe.jsonl. This tool sends only a
small number of ordinary HTTP requests; it does not attempt exploitation.
The request event records the selected Host and expected location. Actual
server/location fields require X-Lab-Server and X-Lab-Location response headers.
"""

import argparse
import http.client
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

CASES = {
    "normal": ("GET", "/", None, "Обычная проверка главной страницы", "location /", [200]),
    "missing": ("GET", "/__lab_missing_page__", None, "Проверка обработки отсутствующей страницы", "location /", [404]),
    "method": ("POST", "/", "lab=method-check", "Проверка реакции на POST к статической странице", "location /", [405]),
}


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def emit(log_file, event):
    line = json.dumps(event, ensure_ascii=False)
    print(line, flush=True)
    with log_file.open("a", encoding="utf-8") as stream:
        stream.write(line + chr(10))


def main():
    parser = argparse.ArgumentParser(description="Rate-limited NGINX lab request generator")
    parser.add_argument("url", help="Base URL of serverA, for example http://10.0.2.15")
    parser.add_argument("--host", help="Host header to select an NGINX server_name")
    parser.add_argument("--mode", choices=("normal", "missing", "method", "mixed"), default="mixed")
    parser.add_argument("--count", type=int, default=3, help="Number of requests (1-50)")
    parser.add_argument("--interval", type=float, default=1.0, help="Seconds between requests (minimum 0.2)")
    parser.add_argument("--log", type=Path, default=Path("nginx-probe.jsonl"))
    args = parser.parse_args()

    target = urlsplit(args.url)
    if target.scheme not in ("http", "https") or not target.hostname or target.username:
        parser.error("url must be an http(s) URL with a hostname and no credentials")
    if not 1 <= args.count <= 50:
        parser.error("--count must be between 1 and 50")
    if args.interval < 0.2:
        parser.error("--interval must be at least 0.2 seconds")

    host = args.host or target.hostname
    if any(char in host for char in (chr(13), chr(10), "/", " ")):
        parser.error("--host must be a hostname, without a path")

    names = ("normal", "missing", "method") if args.mode == "mixed" else (args.mode,)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for number in range(args.count):
        case_name = names[number % len(names)]
        method, path, body, reason, location, expected_status = CASES[case_name]
        headers = {"Host": host, "User-Agent": "MtuciOsaLab5-clientB/1.0", "Accept": "*/*"}
        if body is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"

        emit(args.log, {
            "time": timestamp(), "run_id": run_id, "event": "request",
            "number": number + 1, "mode": case_name, "reason": reason,
            "expected_server": host, "expected_location": location,
            "expected_status": expected_status,
            "request": {"method": method, "path": path, "headers": headers, "body": body},
        })

        connection_type = http.client.HTTPSConnection if target.scheme == "https" else http.client.HTTPConnection
        connection = connection_type(target.hostname, target.port, timeout=5)
        started = time.monotonic()
        try:
            connection.request(method, path, body=body, headers=headers)
            response = connection.getresponse()
            emit(args.log, {
                "time": timestamp(), "run_id": run_id, "event": "response",
                "number": number + 1, "status": response.status,
                "status_expected": response.status in expected_status,
                "duration_ms": round((time.monotonic() - started) * 1000, 1),
                "actual_server": response.getheader("X-Lab-Server"),
                "actual_location": response.getheader("X-Lab-Location"),
            })
            response.read()
        except OSError as error:
            emit(args.log, {
                "time": timestamp(), "run_id": run_id, "event": "error",
                "number": number + 1, "error": str(error),
            })
        finally:
            connection.close()
        if number + 1 < args.count:
            time.sleep(args.interval)


if __name__ == "__main__":
    main()
