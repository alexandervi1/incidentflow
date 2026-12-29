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
# En Linux/macOS el binario es python3; en Windows/Git Bash suele ser python o py.
PYTHON=""
for candidato in python3 python py; do
  if command -v "$candidato" >/dev/null 2>&1 \
     && "$candidato" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
    PYTHON="$candidato"
    break
  fi
done
[ -n "$PYTHON" ] || error "No se encontró Python 3.10 o superior (probado: python3, python, py)."
info "    $("$PYTHON" --version) OK"

info "2/5 Creando entorno virtual .venv..."
if [ ! -d ".venv" ]; then
  "$PYTHON" -m venv .venv || error "No se pudo crear .venv (instale python3-venv)."
else
  info "    .venv ya existe, se reutiliza."
fi
# activate de Windows deja en PATH una ruta "C:\..."; bash separa por ":" y la
# parte en dos, así que se antepone la ruta POSIX del entorno virtual.
convertir_ruta() {
  if command -v cygpath >/dev/null 2>&1; then
    cygpath -u "$1"
  else
    printf '%s' "$1" | sed -E 's#^([A-Za-z]):#/\L\1#; s#\\#/#g'
  fi
}
if [ -d ".venv/bin" ]; then
  VENV_BIN="$(cd .venv/bin && pwd)"
else
  VENV_BIN="$(cd .venv/Scripts && pwd)"
fi
VENV_BIN="$(convertir_ruta "$VENV_BIN")"
VENV_PY="$VENV_BIN/python"
export VIRTUAL_ENV="$(convertir_ruta "$RAIZ/.venv")"
export PATH="$VENV_BIN:$PATH"

info "3/5 Instalando dependencias (backend/requirements-dev.txt)..."
"$VENV_PY" -m pip install --quiet --upgrade pip
"$VENV_PY" -m pip install --quiet -r backend/requirements-dev.txt \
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
