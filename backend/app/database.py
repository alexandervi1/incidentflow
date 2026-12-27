"""Conexión a la base de datos (PostgreSQL en PROD, SQLite en DEV/TEST)."""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool

from .config import settings


class Base(DeclarativeBase):
    pass


def normalizar_url(url: str) -> str:
    """SQLAlchemy 2.1 asume el driver 'psycopg' (v3) para postgresql://;
    el proyecto usa psycopg2-binary, así que se indica explícitamente."""
    if url.startswith("postgresql://"):
        return "postgresql+psycopg2://" + url[len("postgresql://") :]
    if url.startswith("postgres://"):
        return "postgresql+psycopg2://" + url[len("postgres://") :]
    return url


def crear_engine(url: str):
    url = normalizar_url(url)
    if url.startswith("sqlite"):
        opciones = {"connect_args": {"check_same_thread": False}}
        if ":memory:" in url:
            opciones["poolclass"] = StaticPool
        return create_engine(url, **opciones)
    return create_engine(url, pool_pre_ping=True)


engine = crear_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    """Una transacción por solicitud: commit al terminar bien, rollback si algo falla."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def verificar_conexion() -> bool:
    """Usado por GET /health: True si la BD responde a SELECT 1."""
    try:
        with engine.connect() as conexion:
            conexion.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
