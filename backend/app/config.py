"""Configuración por ambiente (DEV, TEST, PROD) leída desde variables de entorno."""

import os
from dataclasses import dataclass

AMBIENTES_VALIDOS = ("dev", "test", "prod")
SECRETO_POR_DEFECTO = "clave-solo-para-desarrollo"
SECRETO_DE_PLANTILLA = "generar_clave_segura_de_32_caracteres_o_mas"
CONTRASENA_POR_DEFECTO = "cambiar_en_entorno_local"
LONGITUD_MIN_SECRETO = 16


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


def _validar_prod(database_url: str, secret_key: str) -> None:
    """PROD no admite valores de desarrollo: es preferible no arrancar a arrancar inseguro."""
    problemas: list[str] = []
    secreto_invalido = (
        not os.getenv("SECRET_KEY")
        or secret_key in (SECRETO_POR_DEFECTO, SECRETO_DE_PLANTILLA)
        or len(secret_key) < LONGITUD_MIN_SECRETO
    )
    if secreto_invalido:
        problemas.append(f"SECRET_KEY propia de al menos {LONGITUD_MIN_SECRETO} caracteres")
    if not database_url.startswith("postgresql"):
        problemas.append("DATABASE_URL de PostgreSQL o variables DB_HOST/DB_NAME/DB_USER/DB_PASSWORD")
    clave_bd = os.getenv("DB_PASSWORD", CONTRASENA_POR_DEFECTO)
    if os.getenv("DB_HOST") and clave_bd in ("", CONTRASENA_POR_DEFECTO):
        problemas.append("DB_PASSWORD distinta del valor de ejemplo")
    if problemas:
        raise RuntimeError(
            "Configuración PROD incompleta o insegura; falta: "
            + "; ".join(problemas)
            + ". Copie .env.prod.example a .env y reemplace los valores de ejemplo."
        )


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
    database_url = _construir_database_url(app_env)
    secret_key = os.getenv("SECRET_KEY", SECRETO_POR_DEFECTO)
    if app_env == "prod":
        _validar_prod(database_url, secret_key)
    return Settings(
        app_env=app_env,
        debug=_a_bool(os.getenv("DEBUG"), por_defecto=(app_env == "dev")),
        database_url=database_url,
        secret_key=secret_key,
        token_expire_minutes=int(os.getenv("TOKEN_EXPIRE_MINUTES", "60")),
    )


settings = cargar_settings()
