#!/usr/bin/env bash
# =============================================================================
# run.sh - Inicia los servicios de IncidentFlow
# Uso:      ./scripts/run.sh dev    API local (uvicorn --reload, DEBUG) + PostgreSQL DEV
#           ./scripts/run.sh prod   Stack completo con Docker Compose (Postgres)
#           ./scripts/run.sh stop   Detiene el stack de Compose y la BD de DEV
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


CONTENEDOR_DEV="incidentflow-db-dev"

iniciar_bd_dev() {  # PostgreSQL 16 solo para DEV, separado de los datos de PROD
  command -v docker >/dev/null 2>&1 || error "DEV usa PostgreSQL en Docker y Docker no está instalado (o defina DATABASE_URL=sqlite:///./incidentflow-dev.db en .env.dev)."
  if docker ps -q --filter "name=^${CONTENEDOR_DEV}$" | grep -q .; then
    info "BD de DEV ya está en ejecución ($CONTENEDOR_DEV)."
  elif docker ps -aq --filter "name=^${CONTENEDOR_DEV}$" | grep -q .; then
    info "Iniciando BD de DEV existente ($CONTENEDOR_DEV)..."
    docker start "$CONTENEDOR_DEV" >/dev/null || error "No se pudo iniciar $CONTENEDOR_DEV."
  else
    info "Creando BD de DEV: PostgreSQL 16 en localhost:${DB_PORT:-5433}..."
    docker run -d --name "$CONTENEDOR_DEV" \
      -e POSTGRES_DB="$DB_NAME" -e POSTGRES_USER="$DB_USER" -e POSTGRES_PASSWORD="$DB_PASSWORD" \
      -p "${DB_PORT:-5433}:5432" -v incidentflow_pgdata_dev:/var/lib/postgresql/data \
      postgres:16-alpine >/dev/null || error "No se pudo crear $CONTENEDOR_DEV."
  fi
  info "Esperando a que PostgreSQL de DEV acepte conexiones..."
  for _ in $(seq 1 30); do
    if docker exec "$CONTENEDOR_DEV" pg_isready -h 127.0.0.1 -U "$DB_USER" -d "$DB_NAME" >/dev/null 2>&1; then
      info "PostgreSQL de DEV listo."
      return 0
    fi
    sleep 1
  done
  error "PostgreSQL de DEV no respondió en 30 s. Revise: docker logs $CONTENEDOR_DEV"
}

case "$MODO" in
  dev)
    ARCHIVO=".env.dev"
    [ -f "$ARCHIVO" ] || { ARCHIVO=".env.dev.example"; info "No existe .env.dev, se usa la plantilla."; }
    cargar_env "$ARCHIVO"
    [ -d ".venv" ] || error "No existe .venv. Ejecute primero ./scripts/setup.sh"
    if [ -z "${DATABASE_URL:-}" ]; then
      iniciar_bd_dev
    else
      info "BD de DEV definida por DATABASE_URL (${DATABASE_URL%%:*}); no se levanta contenedor."
    fi
    # Ruta POSIX del entorno virtual: bash separa PATH por ":" y una ruta
    # "C:\..." quedaría partida en dos entradas.
    convertir_ruta() {
      if command -v cygpath >/dev/null 2>&1; then
        cygpath -u "$1"
      else
        printf '%s' "$1" | sed -E 's#^([A-Za-z]):#/\L\1#; s#\\#/#g'
      fi
    }
    if [ -d ".venv/bin" ]; then VENV_BIN="$(cd .venv/bin && pwd)"; else VENV_BIN="$(cd .venv/Scripts && pwd)"; fi
    VENV_BIN="$(convertir_ruta "$VENV_BIN")"
    export VIRTUAL_ENV="$(convertir_ruta "$RAIZ/.venv")"
    export PATH="$VENV_BIN:$PATH"
    info "Ambiente DEV ($ARCHIVO) -> http://localhost:${BACKEND_PORT:-8000}/docs  (Ctrl+C para detener)"
    cd backend
    exec "$VENV_BIN/python" -m uvicorn app.main:app --reload --host 0.0.0.0 --port "${BACKEND_PORT:-8000}"
    ;;

  prod)
    command -v docker >/dev/null 2>&1 || error "Docker no está instalado."
    docker compose version >/dev/null 2>&1 || error "Docker Compose no está disponible."
    if [ ! -f ".env" ]; then
      # Primera vez: .env con contraseña de BD y SECRET_KEY aleatorias (nunca se suben: .gitignore).
      CLAVE_BD="$(python3 -c 'import secrets; print(secrets.token_hex(16))')"
      CLAVE_JWT="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
      sed -e "s/^DB_PASSWORD=.*/DB_PASSWORD=${CLAVE_BD}/" \
          -e "s/^SECRET_KEY=.*/SECRET_KEY=${CLAVE_JWT}/" .env.prod.example > .env
      info "Se creó .env desde .env.prod.example con DB_PASSWORD y SECRET_KEY aleatorias."
    elif grep -qE '^(DB_PASSWORD=cambiar_en_entorno_local|SECRET_KEY=generar_clave_segura)' .env; then
      error ".env tiene valores de ejemplo y PROD no arranca así. Para regenerarlo (borra los datos de demo): ./scripts/run.sh stop && docker compose down -v && rm .env && ./scripts/run.sh prod"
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
    if docker ps -q --filter "name=^${CONTENEDOR_DEV}$" | grep -q .; then
      docker stop "$CONTENEDOR_DEV" >/dev/null && info "BD de DEV ($CONTENEDOR_DEV) detenida."
    fi
    ;;

  *)
    error "Modo desconocido '$MODO'. Use: dev | prod | stop"
    ;;
esac
