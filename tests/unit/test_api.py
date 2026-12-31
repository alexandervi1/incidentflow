"""Pruebas de la API (TestClient + SQLite en memoria).

Verifican códigos HTTP y contratos JSON que consume el frontend. Las pruebas de
integración contra PostgreSQL/Docker son responsabilidad de tests/integration.
"""

from conftest import registrar_y_login


def test_health_ok(cliente):
    r = cliente.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok" and r.json()["database"] == "ok"
    assert r.json()["environment"] == "test"


def test_health_degraded_si_la_bd_falla(cliente, monkeypatch):
    monkeypatch.setattr("app.main.verificar_conexion", lambda: False)
    r = cliente.get("/health")
    assert r.status_code == 503
    assert r.json() == {**r.json(), "status": "degraded", "database": "error"}


def test_registro_login_me_logout(cliente):
    r = cliente.post(
        "/auth/registro", json={"nombre": "Ana", "email": "ana@example.com", "password": "secreto123"}
    )
    assert r.status_code == 201 and r.json()["rol"] == "admin"
    assert "password" not in r.json() and "password_hash" not in r.json()

    dup = cliente.post(
        "/auth/registro", json={"nombre": "Ana", "email": "ana@example.com", "password": "secreto123"}
    )
    assert dup.status_code == 409

    malo = cliente.post("/auth/login", json={"email": "ana@example.com", "password": "mala"})
    assert malo.status_code == 401

    headers, _ = registrar_y_login(cliente, "Ana", "ana@example.com")
    assert cliente.get("/auth/me", headers=headers).json()["email"] == "ana@example.com"
    assert cliente.post("/auth/logout", headers=headers).status_code == 200
    assert cliente.get("/auth/me", headers=headers).status_code == 401


def test_rutas_protegidas_sin_token(cliente):
    assert cliente.get("/incidencias").status_code == 401
    assert cliente.get("/incidencias", headers={"Authorization": "Bearer xyz"}).status_code == 401


def test_flujo_completo_de_incidencia(cliente, admin, estandar):
    h_admin, _ = admin
    h_user, user = estandar

    r = cliente.post(
        "/incidencias",
        json={"titulo": "Wifi caído", "descripcion": "Piso 2", "prioridad": "Alta"},
        headers=h_user,
    )
    assert r.status_code == 201
    inc = r.json()
    assert inc["prioridad"] == "alta" and inc["estado"] == "pendiente"

    assert (
        cliente.post("/incidencias", json={"titulo": "", "prioridad": "media"}, headers=h_user).status_code
        == 422
    )
    assert (
        cliente.post("/incidencias", json={"titulo": "X", "prioridad": "urgente"}, headers=h_user).status_code
        == 422
    )
    assert cliente.get("/incidencias/9999", headers=h_user).status_code == 404

    url = f"/incidencias/{inc['id']}"
    assert (
        cliente.put(url, json={"descripcion": "Piso 2 y 3"}, headers=h_user).json()["descripcion"]
        == "Piso 2 y 3"
    )
    assert (
        cliente.patch(f"{url}/asignar", json={"responsable_id": user["id"]}, headers=h_admin).json()[
            "responsable_id"
        ]
        == user["id"]
    )
    assert cliente.patch(f"{url}/asignar", json={"responsable_id": 999}, headers=h_admin).status_code == 422
    assert (
        cliente.patch(f"{url}/estado", json={"estado": "cerrada"}, headers=h_user).json()["estado"]
        == "cerrada"
    )
    assert cliente.put(url, json={"titulo": "Otro"}, headers=h_user).status_code == 409
    assert cliente.patch(f"{url}/estado", json={"estado": "en_proceso"}, headers=h_user).status_code == 200

    filtrado = cliente.get(
        "/incidencias",
        params={"prioridad": "alta", "estado": "en_proceso", "responsable_id": user["id"], "q": "wifi"},
        headers=h_user,
    )
    assert [i["id"] for i in filtrado.json()] == [inc["id"]]
    assert cliente.get("/incidencias", params={"estado": "otro"}, headers=h_user).status_code == 422

    acciones = [h["accion"] for h in cliente.get(f"{url}/historial", headers=h_user).json()]
    assert acciones == ["creacion", "actualizacion", "asignacion", "cambio_estado", "reapertura"]

    assert len(cliente.get("/usuarios", headers=h_user).json()) == 2
    assert cliente.get("/indicadores", headers=h_user).json()["total"] == 1

    assert cliente.delete(url, headers=h_user).status_code == 403
    assert cliente.delete(url, headers=h_admin).status_code == 204
    assert cliente.get(url, headers=h_admin).status_code == 404


def test_put_rechaza_campos_desconocidos_y_fecha_nula(cliente, admin):
    headers, _ = admin
    iid = cliente.post("/incidencias", json={"titulo": "X"}, headers=headers).json()["id"]

    desconocido = cliente.put(
        f"/incidencias/{iid}",
        json={"fecha_registro": "2026-12-01T00:00:00"},
        headers=headers,
    )
    assert desconocido.status_code == 422

    cliente.patch(f"/incidencias/{iid}/estado", json={"estado": "resuelta"}, headers=headers)
    nula = cliente.put(f"/incidencias/{iid}", json={"fecha_resolucion": None}, headers=headers)
    assert nula.status_code == 422


def test_metricas(cliente):
    cliente.get("/health")
    datos = cliente.get("/metrics").json()
    assert datos["solicitudes_totales"] >= 1


def test_si_falla_el_commit_responde_500_y_no_guarda(cliente, admin, monkeypatch):
    from sqlalchemy.orm import Session

    headers, _ = admin
    commit_original = Session.commit

    def commit_roto(self):
        raise RuntimeError("fallo simulado al confirmar la transacción")

    monkeypatch.setattr(Session, "commit", commit_roto)
    r = cliente.post("/incidencias", json={"titulo": "No debe quedar", "prioridad": "alta"}, headers=headers)
    assert r.status_code == 500
    monkeypatch.setattr(Session, "commit", commit_original)
    assert cliente.get("/incidencias", headers=headers).json() == []
