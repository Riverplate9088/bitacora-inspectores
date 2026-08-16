#!/bin/sh
set -e

mkdir -p /data/uploads /data/exports

if [ ! -f /data/bitacora.db ]; then
  sqlite3 /data/bitacora.db "SELECT 1;"
  echo "Base SQLite inicializada en /data/bitacora.db"
fi

chmod -R 777 /data
echo "Contenedor de datos listo. Esperando conexiones de la aplicación..."
tail -f /dev/null
