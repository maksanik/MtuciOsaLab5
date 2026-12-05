#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
    echo "Использование: $0 http://<serverA>:80" >&2
    exit 2
fi

server=${1%/}
failed=0
for path in / /lab5-missing-page; do
    if [[ "$path" == / ]]; then
        expected=200
        purpose='проверка доступности главной страницы'
    else
        expected=404
        purpose='проверка ответа на отсутствующую страницу'
    fi
    printf '%s GET %s%s — %s; ожидается HTTP %s\n' \
        "$(date -u +%FT%TZ)" "$server" "$path" "$purpose" "$expected"
    if result=$(curl --silent --show-error --connect-timeout 3 --max-time 5 \
        --output /dev/null --write-out '%{http_code} %{time_total}' "$server$path"); then
        read -r status elapsed <<< "$result"
        printf 'HTTP %s, время %s с\n' "$status" "$elapsed"
        if [[ "$status" != "$expected" ]]; then failed=1; fi
    else
        echo 'Ошибка соединения с nginx' >&2
        failed=1
    fi
done
exit "$failed"
