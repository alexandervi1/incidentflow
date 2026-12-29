"""Pruebas de integración CP-I01..CP-I06 contra PostgreSQL 16 real.

Cubren backend + PostgreSQL, API + lógica de negocio, autenticación y
autorización, interacción entre componentes (asignación, filtros, cascada) y la
atomicidad de la transacción por solicitud.
"""

from sqlalchemy import func, select, text

from app.database import SessionLocal, engine
from app.models import Incidencia, RegistroHistorial, TokenRevocado
from app.repositorio import RepositorioSQL


# CP-I01 - Backend conectado a PostgreSQL y /health reportando la BD
def test_cp_i01_postgresql_responde_y_health_reporta_ok(cliente):
    assert engine.dialect.name == "postgresql"
    with engine.connect() as conexion:
        assert conexion.execute(text("SELECT 1")).scalar_one() == 1
        tablas = set(
            conexion.execute(
                text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
            ).scalars()
        )
    assert {"usuarios", "incidencias", "historial", "tokens_revocados"} <= tablas

    salud = cliente.get("/health")
    assert salud.status_code == 200
    assert salud.json()["database"] == "ok"
    assert salud.json()["environment"] == "test"


# CP-I02 - API y lógica de negocio persisten de verdad en PostgreSQL
def test_cp_i02_api_persiste_incidencia_e_historial(cliente, admin):
    headers, usuario = admin
    respuesta = cliente.post(
        "/incidencias",
        json={"titulo": "Base de datos caída", "descripcion": "Piso 1", "prioridad": "crítica"},
        headers=headers,
    )
    assert respuesta.status_code == 201
    incidencia_id = respuesta.json()["id"]

    with SessionLocal() as db:
        incidencia = db.get(Incidencia, incidencia_id)
        assert incidencia is not None
        assert incidencia.titulo == "Base de datos caída"
        assert incidencia.prioridad == "critica"
        assert incidencia.creador_id == usuario["id"]
        acciones = list(
            db.scalars(
                select(RegistroHistorial.accion).where(
                    RegistroHistorial.incidencia_id == incidencia_id
                )
            )
        )
    assert acciones == ["creacion"]


# CP-I03 - Autenticación, autorización por rol y logout contra la tabla de tokens
def test_cp_i03_autenticacion_autorizacion_y_logout(cliente, admin, estandar):
    headers_admin, _ = admin
    headers_estandar, _ = estandar

    assert cliente.get("/incidencias").status_code == 401
    assert cliente.get("/auth/me", headers=headers_estandar).json()["email"] == "usuario@integracion.dev"

    creada = cliente.post(
        "/incidencias", json={"titulo": "Solo un admin la borra"}, headers=headers_estandar
    )
    incidencia_id = creada.json()["id"]
    assert cliente.delete(f"/incidencias/{incidencia_id}", headers=headers_estandar).status_code == 403
    assert cliente.delete(f"/incidencias/{incidencia_id}", headers=headers_admin).status_code == 204

    assert cliente.post("/auth/logout", headers=headers_estandar).status_code == 200
    assert cliente.get("/auth/me", headers=headers_estandar).status_code == 401
    with SessionLocal() as db:
        assert db.scalar(select(func.count(TokenRevocado.jti))) == 1


# CP-I04 - Reglas de negocio, historial persistido e indicadores sobre PostgreSQL
def test_cp_i04_maquina_de_estados_historial_e_indicadores(cliente, admin):
    headers, _ = admin
    incidencia_id = cliente.post(
        "/incidencias", json={"titulo": "VPN intermitente", "prioridad": "alta"}, headers=headers
    ).json()["id"]
    url = f"/incidencias/{incidencia_id}"

    assert cliente.patch(f"{url}/estado", json={"estado": "resuelta"}, headers=headers).status_code == 200
    assert cliente.patch(f"{url}/estado", json={"estado": "cerrada"}, headers=headers).status_code == 200
    assert cliente.put(url, json={"titulo": "No permitido"}, headers=headers).status_code == 409
    assert cliente.patch(f"{url}/estado", json={"estado": "en_proceso"}, headers=headers).status_code == 200

    historial = cliente.get(f"{url}/historial", headers=headers).json()
    assert [h["accion"] for h in historial] == [
        "creacion",
        "cambio_estado",
        "cambio_estado",
        "reapertura",
    ]

    indicadores = cliente.get("/indicadores", headers=headers).json()
    assert indicadores["total"] == 1
    assert indicadores["por_estado"]["en_proceso"] == 1
    assert indicadores["porcentaje_resueltas"] == 0.0
    assert indicadores["tiempo_promedio_resolucion_horas"] is None


# CP-I05 - Asignación con clave foránea, filtros SQL y borrado en cascada
def test_cp_i05_asignacion_filtros_y_borrado_en_cascada(cliente, admin, estandar):
    headers_admin, _ = admin
    _, responsable = estandar

    incidencia_id = cliente.post(
        "/incidencias", json={"titulo": "WiFi lento", "prioridad": "media"}, headers=headers_admin
    ).json()["id"]

    asignada = cliente.patch(
        f"/incidencias/{incidencia_id}/asignar",
        json={"responsable_id": responsable["id"]},
        headers=headers_admin,
    )
    assert asignada.status_code == 200
    assert asignada.json()["responsable_id"] == responsable["id"]

    filtradas = cliente.get(
        "/incidencias",
        params={"responsable_id": responsable["id"], "q": "wifi"},
        headers=headers_admin,
    ).json()
    assert [incidencia["id"] for incidencia in filtradas] == [incidencia_id]

    with SessionLocal() as db:
        incidencia = db.get(Incidencia, incidencia_id)
        assert incidencia.responsable is not None
        assert incidencia.responsable.email == "usuario@integracion.dev"
        assert db.scalar(select(func.count(RegistroHistorial.id))) == 2

    assert cliente.delete(f"/incidencias/{incidencia_id}", headers=headers_admin).status_code == 204
    with SessionLocal() as db:
        assert db.get(Incidencia, incidencia_id) is None
        historial_restante = db.scalar(
            select(func.count(RegistroHistorial.id)).where(
                RegistroHistorial.incidencia_id == incidencia_id
            )
        )
    assert historial_restante == 0


# CP-I06 - Atomicidad: si falla el historial, PostgreSQL no guarda la incidencia
def test_cp_i06_fallo_al_registrar_historial_no_deja_datos(cliente, admin, monkeypatch):
    headers, _ = admin

    def fallar(self, registro):
        raise RuntimeError("fallo simulado al escribir el historial")

    monkeypatch.setattr(RepositorioSQL, "agregar_historial", fallar)
    respuesta = cliente.post("/incidencias", json={"titulo": "No debe quedar"}, headers=headers)
    assert respuesta.status_code == 500

    with SessionLocal() as db:
        assert db.scalar(select(func.count(Incidencia.id))) == 0
        assert db.scalar(select(func.count(RegistroHistorial.id))) == 0
