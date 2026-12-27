"""Configuración común de pytest: ambiente TEST con SQLite en memoria."""

import os
import sys
from pathlib import Path

# El ambiente TEST se fija ANTES de importar la aplicación.
os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ.setdefault("SECRET_KEY", "clave-de-pruebas-unitarias-incidentflow-0123456789")

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "backend"))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture()
def cliente():
    """Cliente HTTP con una base de datos limpia en cada prueba."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)


def registrar_y_login(cliente, nombre, email, password="secreto123"):
    cliente.post("/auth/registro", json={"nombre": nombre, "email": email, "password": password})
    r = cliente.post("/auth/login", json={"email": email, "password": password})
    datos = r.json()
    return {"Authorization": f"Bearer {datos['access_token']}"}, datos["usuario"]


@pytest.fixture()
def admin(cliente):
    """Primer usuario registrado -> rol admin."""
    return registrar_y_login(cliente, "Admin", "admin@example.com")


@pytest.fixture()
def estandar(cliente, admin):
    """Segundo usuario registrado -> rol estandar."""
    return registrar_y_login(cliente, "Usuario Estandar", "user@example.com")
