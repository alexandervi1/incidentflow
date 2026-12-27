"""Configuración por ambiente (DEV, TEST, PROD) leída desde variables de entorno."""

import os
from dataclasses import dataclass

AMBIENTES_VALIDOS = ("dev", "test", "prod")


def _a_bool(valor: str | None, por_defecto: bool = False) -> bool:
    if valor is None:
        return por_defecto
    return valor.strip().lower() in ("1", "true", "yes", "si", "on")


def _construir_database_url(app_env: str) -> str:
    """Prioridad: DATABASE_URL > variables DB_* > SQLite según ambiente."""
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    host = os.getenv("DB_HOST")
    if host:
        usuario = os.getenv("DB_USER", "incidentflow_user")
        clave = os.getenv("DB_PASSWORD", "")
        puerto = os.getenv("DB_PORT", "5432")
        nombre = os.getenv("DB_NAME", "incidentflow")
        return f"postgresql://{usuario}:{clave}@{host}:{puerto}/{nombre}"
    if app_env == "test":
        return "sqlite:///:memory:"
    return "sqlite:///./incidentflow-dev.db"


@dataclass(frozen=True)
class Settings:
    app_env: str
    debug: bool
    database_url: str
    secret_key: str
    token_expire_minutes: int
    version: str = "1.0.0"


def cargar_settings() -> Settings:
    app_env = os.getenv("APP_ENV", "dev").strip().lower()
    if app_env not in AMBIENTES_VALIDOS:
        app_env = "dev"
    return Settings(
        app_env=app_env,
        debug=_a_bool(os.getenv("DEBUG"), por_defecto=(app_env == "dev")),
        database_url=_construir_database_url(app_env),
        secret_key=os.getenv("SECRET_KEY", "clave-solo-para-desarrollo"),
        token_expire_minutes=int(os.getenv("TOKEN_EXPIRE_MINUTES", "60")),
    )


settings = cargar_settings()
