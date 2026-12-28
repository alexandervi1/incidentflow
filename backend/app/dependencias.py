"""Dependencias de FastAPI: sesión de BD, servicios y usuario autenticado."""

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .errores import NoAutenticadoError
from .models import Usuario
from .repositorio import RepositorioSQL
from .servicios import GestorIncidencias, ServicioAutenticacion

esquema_bearer = HTTPBearer(auto_error=False)


# scope="function": el commit de get_db termina ANTES de enviar la respuesta;
# si falla, el cliente recibe 500 y no un 201 de algo que no se guardó.
def get_repositorio(db: Session = Depends(get_db, scope="function")) -> RepositorioSQL:
    return RepositorioSQL(db)


def get_gestor(repo: RepositorioSQL = Depends(get_repositorio)) -> GestorIncidencias:
    return GestorIncidencias(repo)


def get_auth(repo: RepositorioSQL = Depends(get_repositorio)) -> ServicioAutenticacion:
    return ServicioAutenticacion(repo, settings)


def get_token(
    credenciales: HTTPAuthorizationCredentials | None = Depends(esquema_bearer),
) -> str:
    if credenciales is None or not credenciales.credentials:
        raise NoAutenticadoError("Se requiere iniciar sesión (token Bearer)")
    return credenciales.credentials


def get_usuario_actual(
    token: str = Depends(get_token),
    auth: ServicioAutenticacion = Depends(get_auth),
) -> Usuario:
    return auth.usuario_desde_token(token)
