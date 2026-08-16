#!/usr/bin/env bash
# Levanta la bitácora sin docker-compose v1 (evita error ContainerConfig)
set -euo pipefail

cd "$(dirname "$0")/.."
VOLUME_NAME="bitacora_data"

echo "==> Limpiando contenedores viejos..."
docker rm -f bitacora-app bitacora-db 2>/dev/null || true

echo "==> Creando volumen de datos..."
docker volume create "$VOLUME_NAME" >/dev/null

echo "==> Construyendo imágenes..."
docker build -t bitacora-db -f db/Dockerfile .
docker build -t bitacora-app .

echo "==> Iniciando contenedor de datos..."
docker run -d \
  --name bitacora-db \
  -v "${VOLUME_NAME}:/data" \
  bitacora-db

echo "==> Iniciando aplicación en http://localhost:5000 ..."
docker run -d \
  --name bitacora-app \
  -p 5000:5000 \
  -v "${VOLUME_NAME}:/data" \
  -e DATA_DIR=/data \
  -e DATABASE_PATH=/data/bitacora.db \
  -e UPLOAD_DIR=/data/uploads \
  -e EXPORT_DIR=/data/exports \
  -e FLASK_DEBUG=0 \
  bitacora-app

sleep 2
if docker ps --filter name=bitacora-app --filter status=running -q | grep -q .; then
  echo ""
  echo "Listo. Abrí: http://localhost:5000"
  echo "Para ver logs: docker logs -f bitacora-app"
  echo "Para detener:  docker rm -f bitacora-app bitacora-db"
else
  echo "Error: el contenedor de la app no arrancó. Logs:"
  docker logs bitacora-app 2>&1 | tail -20
  exit 1
fi
