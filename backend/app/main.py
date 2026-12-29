"""Punto de entrada de la API IncidentFlow (uvicorn app.main:app)."""

import logging
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

from . import models  # noqa: F401  (registra las tablas en Base.metadata)
from .config import settings
from .database import Base, engine, verificar_conexion
from .errores import IncidentFlowError
from .rutas import router_auth, router_incidencias, router_indicadores, router_usuarios

logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s level=%(levelname)s logger=%(name)s %(message)s",
)
logger = logging.getLogger("incidentflow")

# Métricas básicas en memoria (RNF08 / monitoreo)
METRICAS = {"solicitudes_totales": 0, "errores_4xx": 0, "errores_5xx": 0, "tiempo_total_ms": 0.0}
INICIO = time.time()


def crear_tablas(reintentos: int = 10, espera_segundos: float = 2.0) -> None:
    for intento in range(1, reintentos + 1):
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("event=db_ready intento=%s", intento)
            return
        except Exception as exc:  # pragma: no cover - depende de la BD externa
            logger.warning("event=db_no_disponible intento=%s error=%s", intento, exc)
            time.sleep(espera_segundos)
    raise RuntimeError("No se pudo conectar a la base de datos")  # pragma: no cover


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI):
    logger.info("event=startup env=%s debug=%s", settings.app_env, settings.debug)
    crear_tablas()
    yield
    logger.info("event=shutdown")


app = FastAPI(
    title="IncidentFlow API",
    description="API REST para registrar, gestionar y dar seguimiento a incidencias.",
    version=settings.version,
    debug=settings.debug,
    lifespan=ciclo_de_vida,
)


@app.middleware("http")
async def registrar_solicitud(request: Request, call_next):
    inicio = time.perf_counter()
    try:
        respuesta = await call_next(request)
    except Exception:
        METRICAS["solicitudes_totales"] += 1
        METRICAS["errores_5xx"] += 1
        logger.exception("event=error_no_controlado method=%s path=%s", request.method, request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Error interno del servidor"})
    duracion = (time.perf_counter() - inicio) * 1000
    METRICAS["solicitudes_totales"] += 1
    METRICAS["tiempo_total_ms"] += duracion
    if 400 <= respuesta.status_code < 500:
        METRICAS["errores_4xx"] += 1
    elif respuesta.status_code >= 500:
        METRICAS["errores_5xx"] += 1
    nivel = logging.WARNING if respuesta.status_code >= 400 else logging.INFO
    logger.log(
        nivel,
        "event=request method=%s path=%s status=%s duration_ms=%.1f",
        request.method,
        request.url.path,
        respuesta.status_code,
        duracion,
    )
    return respuesta


@app.exception_handler(IncidentFlowError)
async def manejar_error_dominio(_: Request, exc: IncidentFlowError):
    return JSONResponse(status_code=exc.codigo_http, content={"detail": exc.mensaje})


@app.get("/health", tags=["Monitoreo"])
def health(response: Response):
    """200 + status ok si la BD responde; 503 + status degraded si no."""
    bd_ok = verificar_conexion()
    if not bd_ok:
        response.status_code = 503
        logger.error("event=health_degraded database=error")
    return {
        "status": "ok" if bd_ok else "degraded",
        "database": "ok" if bd_ok else "error",
        "environment": settings.app_env,
        "version": settings.version,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


@app.get("/metrics", tags=["Monitoreo"])
def metricas():
    total = METRICAS["solicitudes_totales"]
    return {
        "uptime_segundos": round(time.time() - INICIO, 1),
        "solicitudes_totales": total,
        "errores_4xx": METRICAS["errores_4xx"],
        "errores_5xx": METRICAS["errores_5xx"],
        "tiempo_promedio_ms": round(METRICAS["tiempo_total_ms"] / total, 2) if total else 0.0,
    }


app.include_router(router_auth)
app.include_router(router_usuarios)
app.include_router(router_incidencias)
app.include_router(router_indicadores)
