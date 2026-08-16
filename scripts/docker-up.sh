#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "==> Limpiando contenedores viejos de bitácora..."
docker rm -f bitacora-app bitacora-db 2>/dev/null || true
for id in $(docker ps -aq --filter name=bitacora 2>/dev/null); do
  docker rm -f "$id" 2>/dev/null || true
done

if docker compose version >/dev/null 2>&1; then
  echo "==> Usando Docker Compose v2..."
  docker compose up --build --force-recreate "$@"
elif command -v docker-compose >/dev/null 2>&1; then
  echo "==> Usando docker-compose v1 (si falla, instalá: sudo apt install docker-compose-v2)"
  docker-compose up --build --force-recreate "$@"
else
  echo "Error: no se encontró docker compose ni docker-compose."
  exit 1
fi
