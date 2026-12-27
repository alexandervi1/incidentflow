#!/usr/bin/env bash
# =============================================================================
# run.sh - Inicia los servicios de IncidentFlow
# Uso:      ./scripts/run.sh dev    API local (uvicorn --reload, DEBUG, SQLite)
#           ./scripts/run.sh prod   Stack completo con Docker Compose (Postgres)
#           ./scripts/run.sh stop   Detiene el stack de Docker Compose
# Salida:   0 = servicios en ejecución | 1 = error
# =============================================================================
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ"

MODO="${1:-prod}"
info()  { echo "[run] $*"; }
error() { echo "[run][ERROR] $*" >&2; exit 1; }

cargar_env() {  # exporta las variables de un archivo .env
  set -a
  # shellcheck disable=SC1090
  source "$1"
  set +a
}

case "$MODO" in
  dev)
    ARCHIVO=".env.dev"
    [ -f "$ARCHIVO" ] || { ARCHIVO=".env.dev.example"; info "No existe .env.dev, se usa la plantilla."; }
    cargar_env "$ARCHIVO"
    [ -d ".venv" ] || error "No existe .venv. Ejecute primero ./scripts/setup.sh"
    # shellcheck disable=SC1091
    source .venv/bin/activate
    info "Ambiente DEV ($ARCHIVO) -> http://localhost:${BACKEND_PORT:-8000}/docs  (Ctrl+C para detener)"
    cd backend
    exec uvicorn app.main:app --reload --host 0.0.0.0 --port "${BACKEND_PORT:-8000}"
    ;;

  prod)
    command -v docker >/dev/null 2>&1 || error "Docker no está instalado."
    docker compose version >/dev/null 2>&1 || error "Docker Compose no está disponible."
    if [ ! -f ".env" ]; then
      cp .env.prod.example .env
      info "AVISO: se creó .env desde .env.prod.example; cambie DB_PASSWORD y SECRET_KEY."
    fi
    info "Validando compose.yaml..."
    docker compose config -q || error "compose.yaml no es válido."
    info "Construyendo y levantando servicios (db, backend, frontend)..."
    docker compose up -d --build || error "docker compose up falló."
    PUERTO="$(grep -E '^BACKEND_PORT=' .env | cut -d= -f2 || true)"
    URL="http://localhost:${PUERTO:-8000}/health"
    info "Esperando a que la API responda en $URL ..."
    for _ in $(seq 1 30); do
      if curl -fsS "$URL" >/dev/null 2>&1; then
        info "API disponible: $(curl -fsS "$URL")"
        docker compose ps
        info "Frontend: http://localhost:8080 | Swagger: http://localhost:${PUERTO:-8000}/docs"
        exit 0
      fi
      sleep 2
    done
    docker compose ps
    error "La API no respondió en 60 s. Revise: docker compose logs backend"
    ;;

  stop)
    docker compose down || error "No se pudo detener el stack."
    info "Servicios detenidos (los datos siguen en el volumen pgdata)."
    ;;

  *)
    error "Modo desconocido '$MODO'. Use: dev | prod | stop"
    ;;
esac
