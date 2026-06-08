#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
DURATION_SECONDS="${DURATION_SECONDS:-180}"
SLEEP_SECONDS="${SLEEP_SECONDS:-0.2}"
END_AT=$((SECONDS + DURATION_SECONDS))

echo "Generating traffic against ${BASE_URL} for ${DURATION_SECONDS}s"

while [ "${SECONDS}" -lt "${END_AT}" ]; do
  curl -fsS "${BASE_URL}/checkout" >/dev/null || true
  curl -fsS "${BASE_URL}/inventory" >/dev/null || true
  curl -fsS "${BASE_URL}/payment" >/dev/null || true
  sleep "${SLEEP_SECONDS}"
done
