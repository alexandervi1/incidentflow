"""Configuración de las pruebas de integración (CP-I) contra PostgreSQL real.

Requieren `DATABASE_URL` apuntando a PostgreSQL 16 (el pipeline de CI levanta un
servicio `postgres`). Sin esa variable la carpeta se omite, para que un
`pytest tests/unit` o un entorno sin Docker no fallen.
"""

import os
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "backend"))

if not os.getenv("DATABASE_URL", "").startswith("postgresql"):
    pytest.skip(
        "Las pruebas de integración necesitan DATABASE_URL de PostgreSQL "
        "(en CI lo aporta el servicio postgres; en local, un contenedor postgres:16-alpine).",
        allow_module_level=True,
    )

# El ambiente se fija antes de importar la aplicación.
os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("SECRET_KEY", "clave-de-integracion-local-0123456789abcdef")
os.environ.setdefault("TOKEN_EXPIRE_MINUTES", "15")

from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture()
def cliente():
    """Cliente HTTP con el esquema recreado en PostgreSQL en cada prueba."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)


def registrar_y_login(cliente, nombre, email, password="secreto123"):
    cliente.post("/auth/registro", json={"nombre": nombre, "email": email, "password": password})
    respuesta = cliente.post("/auth/login", json={"email": email, "password": password})
    datos = respuesta.json()
    return {"Authorization": f"Bearer {datos['access_token']}"}, datos["usuario"]


@pytest.fixture()
def admin(cliente):
    """Primer usuario registrado: rol admin."""
    return registrar_y_login(cliente, "Admin Integracion", "admin@integracion.dev")


@pytest.fixture()
def estandar(cliente, admin):
    """Segundo usuario registrado: rol estandar, sirve como responsable."""
    return registrar_y_login(cliente, "Usuario Integracion", "usuario@integracion.dev")
