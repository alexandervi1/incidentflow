#!/usr/bin/env bash
# =============================================================================
# setup.sh - Prepara el ambiente de IncidentFlow
# Uso:      chmod +x scripts/*.sh   (solo la primera vez)
#           ./scripts/setup.sh
# Hace:     verifica Python >= 3.10, crea .venv, instala dependencias del
#           backend y crea .env.dev a partir de la plantilla si no existe.
# Salida:   0 = ambiente listo | 1 = error
# =============================================================================
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ"

info()  { echo "[setup] $*"; }
error() { echo "[setup][ERROR] $*" >&2; exit 1; }

info "1/5 Verificando Python..."
command -v python3 >/dev/null 2>&1 || error "python3 no está instalado."
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
  || error "Se requiere Python 3.10 o superior (actual: $(python3 --version))."
info "    $(python3 --version) OK"

info "2/5 Creando entorno virtual .venv..."
if [ ! -d ".venv" ]; then
  python3 -m venv .venv || error "No se pudo crear .venv (instale python3-venv)."
else
  info "    .venv ya existe, se reutiliza."
fi
# shellcheck disable=SC1091
source .venv/bin/activate

info "3/5 Instalando dependencias (backend/requirements-dev.txt)..."
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r backend/requirements-dev.txt \
  || error "Falló la instalación de dependencias."

info "4/5 Preparando archivos de ambiente..."
if [ ! -f ".env.dev" ]; then
  cp .env.dev.example .env.dev
  info "    Se creó .env.dev desde .env.dev.example"
else
  info "    .env.dev ya existe, no se modifica."
fi

info "5/5 Verificando Docker (necesario solo para el ambiente PROD)..."
if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  info "    $(docker --version) / $(docker compose version --short) OK"
else
  info "    AVISO: Docker o Docker Compose no disponibles; './scripts/run.sh prod' no funcionará."
fi

info "Ambiente listo. Siguientes pasos:"
info "    ./scripts/test.sh       -> ejecutar pruebas"
info "    ./scripts/run.sh dev    -> API local con recarga en http://localhost:8000/docs"
info "    ./scripts/run.sh prod   -> stack completo con Docker Compose"
exit 0
