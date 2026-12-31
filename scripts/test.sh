#!/usr/bin/env bash
# =============================================================================
# test.sh - Ejecuta análisis estático, pruebas automatizadas y cobertura
# Uso:      ./scripts/test.sh
# Hace:     carga el ambiente TEST (SQLite en memoria), ejecuta ruff y pytest
#           con cobertura mínima de 80 %. Funciona igual en local y en CI.
# Reportes: htmlcov/index.html, htmlcov/coverage.xml, htmlcov/junit.xml
# Salida:   0 = todo aprobado | 1 = fallaron análisis, pruebas o cobertura
# =============================================================================
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ"

info()  { echo "[test] $*"; }
error() { echo "[test][ERROR] $*" >&2; exit 1; }

# En local usa .venv; en CI usa el Python del runner.
if [ -d ".venv" ]; then
  # Ruta POSIX del entorno virtual: bash separa PATH por ":" y una ruta
  # "C:\..." quedaría partida en dos entradas.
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
else
  VENV_PY="$(command -v python3 || command -v python)"
fi
"$VENV_PY" -c 'import pytest' 2>/dev/null \
  || error "pytest no está instalado. Ejecute ./scripts/setup.sh"

ARCHIVO=".env.test"
[ -f "$ARCHIVO" ] || ARCHIVO=".env.test.example"
set -a
# shellcheck disable=SC1090
source "$ARCHIVO"
set +a
info "Ambiente: APP_ENV=$APP_ENV ($ARCHIVO)"

info "1/2 Análisis estático con ruff..."
"$VENV_PY" -m ruff check --config backend/ruff.toml backend tests \
  || error "ruff encontró problemas."
info "    Sin problemas."

info "2/2 Pruebas unitarias, POO y API con cobertura (mínimo 80 %)..."
mkdir -p htmlcov
if "$VENV_PY" -m pytest tests/unit \
     --cov=backend/app --cov-report=term-missing \
     --cov-report=html:htmlcov --cov-report=xml:htmlcov/coverage.xml \
     --junitxml=htmlcov/junit.xml --cov-fail-under=80; then
  info "Todas las pruebas pasaron. Reporte HTML: htmlcov/index.html"
  exit 0
else
  error "Fallaron pruebas o la cobertura es menor a 80 %."
fi
