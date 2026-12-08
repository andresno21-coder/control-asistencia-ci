#!/bin/sh
# Comprueba que los dos contenedores quedaron arriba y comunicados, y ejecuta
# la operacion de ejemplo (marcar entrada y salida). La usan Jenkins,
# GitHub Actions y Semaphore, para que las tres herramientas verifiquen lo mismo.
set -e

echo "== Esperando a que la aplicacion responda =="
listo=0
for intento in $(seq 1 30); do
  if docker exec asistencia_web python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:5000/health', timeout=3).read().decode())"; then
    listo=1
    break
  fi
  sleep 2
done
if [ "$listo" != "1" ]; then
  echo "La aplicacion no respondio en /health"
  exit 1
fi

echo "== Operacion de ejemplo: marcar entrada y salida =="
docker exec asistencia_web python scripts/operacion_ejemplo.py

echo "== Contenedores =="
docker ps --filter "name=asistencia_" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
