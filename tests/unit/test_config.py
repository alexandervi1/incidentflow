"""Pruebas de la configuración por ambiente (DEV / TEST / PROD)."""

import pytest

from app.config import cargar_settings


@pytest.fixture()
def entorno_limpio(monkeypatch):
    for var in (
        "APP_ENV",
        "DEBUG",
        "DATABASE_URL",
        "DB_HOST",
        "DB_USER",
        "DB_PASSWORD",
        "DB_PORT",
        "DB_NAME",
    ):
        monkeypatch.delenv(var, raising=False)
    return monkeypatch


def test_dev_por_defecto_con_debug_y_sqlite(entorno_limpio):
    s = cargar_settings()
    assert (s.app_env, s.debug) == ("dev", True)
    assert s.database_url.startswith("sqlite:///./")


def test_test_usa_sqlite_en_memoria(entorno_limpio):
    entorno_limpio.setenv("APP_ENV", "test")
    assert cargar_settings().database_url == "sqlite:///:memory:"


def test_prod_construye_url_postgres_desde_db_vars(entorno_limpio):
    entorno_limpio.setenv("APP_ENV", "PROD")
    entorno_limpio.setenv("DEBUG", "false")
    entorno_limpio.setenv("DB_HOST", "db")
    entorno_limpio.setenv("DB_USER", "u")
    entorno_limpio.setenv("DB_PASSWORD", "p")
    s = cargar_settings()
    assert (s.app_env, s.debug) == ("prod", False)
    assert s.database_url == "postgresql://u:p@db:5432/incidentflow"


def test_ambiente_invalido_vuelve_a_dev(entorno_limpio):
    entorno_limpio.setenv("APP_ENV", "staging")
    assert cargar_settings().app_env == "dev"


def test_prod_exige_secret_key_propia(entorno_limpio):
    entorno_limpio.setenv("APP_ENV", "prod")
    entorno_limpio.setenv("DB_HOST", "db")
    entorno_limpio.setenv("DB_PASSWORD", "p")
    entorno_limpio.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        cargar_settings()


def test_prod_rechaza_secret_key_de_desarrollo(entorno_limpio):
    entorno_limpio.setenv("APP_ENV", "prod")
    entorno_limpio.setenv("DB_HOST", "db")
    entorno_limpio.setenv("DB_PASSWORD", "p")
    entorno_limpio.setenv("SECRET_KEY", "clave-solo-para-desarrollo")
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        cargar_settings()


def test_prod_exige_destino_postgres(entorno_limpio):
    entorno_limpio.setenv("APP_ENV", "prod")
    entorno_limpio.setenv("SECRET_KEY", "clave-de-produccion-de-32-caracteres")
    with pytest.raises(RuntimeError, match="PostgreSQL"):
        cargar_settings()


def test_prod_rechaza_password_de_ejemplo(entorno_limpio):
    entorno_limpio.setenv("APP_ENV", "prod")
    entorno_limpio.setenv("SECRET_KEY", "clave-de-produccion-de-32-caracteres")
    entorno_limpio.setenv("DB_HOST", "db")
    entorno_limpio.setenv("DB_PASSWORD", "cambiar_en_entorno_local")
    with pytest.raises(RuntimeError, match="DB_PASSWORD"):
        cargar_settings()


def test_url_postgres_usa_driver_psycopg2():
    from app.database import normalizar_url

    assert normalizar_url("postgresql://u:p@db:5432/x") == "postgresql+psycopg2://u:p@db:5432/x"
    assert normalizar_url("postgres://u:p@db/x") == "postgresql+psycopg2://u:p@db/x"
    assert normalizar_url("sqlite:///:memory:") == "sqlite:///:memory:"


def test_prod_rechaza_secret_key_de_la_plantilla(entorno_limpio):
    entorno_limpio.setenv("APP_ENV", "prod")
    entorno_limpio.setenv("DB_HOST", "db")
    entorno_limpio.setenv("DB_PASSWORD", "p")
    entorno_limpio.setenv("SECRET_KEY", "generar_clave_segura_de_32_caracteres_o_mas")
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        cargar_settings()
