"""Pruebas de SOFTWARE ORIENTADO A OBJETOS (CP-OO01 ... CP-OO05).

Evalúan métodos, estados de objetos, interacción entre clases, manejo de
excepciones y dependencias reemplazadas por mocks (unittest.mock).
"""

from unittest.mock import MagicMock

import pytest

from app.config import Settings
from app.errores import ConflictoError, NoAutenticadoError, NoEncontradoError, ReglaNegocioError
from app.models import Incidencia, RegistroHistorial, Usuario
from app.servicios import GestorIncidencias, ServicioAutenticacion


def repo_mock():
    """Repositorio simulado: guardar() asigna id como lo haría la BD."""
    repo = MagicMock()
    contador = {"id": 0}

    def guardar(obj):
        if getattr(obj, "id", None) is None:
            contador["id"] += 1
            obj.id = contador["id"]
        return obj

    repo.guardar.side_effect = guardar
    repo.agregar_historial.side_effect = guardar
    return repo


@pytest.fixture()
def usuario():
    u = Usuario("Kevin", "kevin@example.com", "secreto123", "admin")
    u.id = 100
    return u


# CP-OO01 - Estados del objeto Incidencia (máquina de estados completa)
def test_cp_oo01_transiciones_de_estado_del_objeto():
    inc = Incidencia("Caída de red")
    recorrido = ["en_proceso", "resuelta", "cerrada", "pendiente"]
    resultados = [inc.cambiar_estado(e) for e in recorrido]
    assert resultados == [
        ("pendiente", "en_proceso"),
        ("en_proceso", "resuelta"),
        ("resuelta", "cerrada"),
        ("cerrada", "pendiente"),
    ]
    assert inc.estado == "pendiente" and not inc.cerrada


# CP-OO02 - Interacción GestorIncidencias -> Repositorio (mock) al crear
def test_cp_oo02_gestor_guarda_y_registra_historial(usuario):
    repo = repo_mock()
    gestor = GestorIncidencias(repo)
    inc = gestor.crear_incidencia(usuario, "Servidor caído", "desc", "critica")

    repo.guardar.assert_called_once_with(inc)
    repo.agregar_historial.assert_called_once()
    registro = repo.agregar_historial.call_args.args[0]
    assert isinstance(registro, RegistroHistorial)
    assert (registro.incidencia_id, registro.usuario_id, registro.accion) == (inc.id, 100, "creacion")
    assert inc.creador_id == 100


# CP-OO03 - Interacción Gestor + Usuario + Incidencia al asignar (regla 4 con mock)
def test_cp_oo03_asignacion_consulta_usuario_en_repositorio(usuario):
    repo = repo_mock()
    inc = Incidencia("VPN")
    inc.id = 5
    responsable = Usuario("Andrea", "andrea@example.com", "secreto123")
    responsable.id = 2
    repo.obtener_incidencia.return_value = inc
    repo.obtener_usuario.return_value = responsable

    resultado = GestorIncidencias(repo).asignar_responsable(5, usuario, 2)

    repo.obtener_usuario.assert_called_once_with(2)
    assert resultado.responsable_id == 2
    assert "Andrea" in repo.agregar_historial.call_args.args[0].detalle

    # Usuario inexistente: el repositorio devuelve None -> excepción y no se guarda nada
    repo.reset_mock()
    repo.obtener_usuario.return_value = None
    with pytest.raises(ReglaNegocioError):
        GestorIncidencias(repo).asignar_responsable(5, usuario, 999)
    repo.guardar.assert_not_called()


# CP-OO04 - Manejo de excepciones: incidencia inexistente y actualización sin cambios
def test_cp_oo04_excepciones_y_actualizacion_sin_cambios(usuario):
    repo = repo_mock()
    repo.obtener_incidencia.return_value = None
    gestor = GestorIncidencias(repo)
    with pytest.raises(NoEncontradoError):
        gestor.obtener_incidencia(404)
    with pytest.raises(NoEncontradoError):
        gestor.obtener_historial(404)

    inc = Incidencia("Mismo título")
    inc.id = 1
    repo.obtener_incidencia.return_value = inc
    gestor.actualizar_incidencia(1, usuario, titulo="Mismo título")
    repo.guardar.assert_not_called()  # sin cambios reales no se persiste ni se registra historial
    repo.agregar_historial.assert_not_called()


# CP-OO05 - ServicioAutenticacion con repositorio mock: rol, duplicados, token y logout
def test_cp_oo05_servicio_autenticacion_con_mock():
    repo = repo_mock()
    repo.obtener_usuario_por_email.return_value = None
    repo.contar_usuarios.return_value = 0
    repo.token_revocado.return_value = False
    auth = ServicioAutenticacion(
        repo, Settings("test", False, "sqlite://", "clave-de-pruebas-poo-incidentflow-0123456789", 5)
    )

    primero = auth.registrar("Admin", "admin@example.com", "secreto123")
    assert primero.rol == "admin"
    repo.contar_usuarios.return_value = 1
    assert auth.registrar("Otro", "otro@example.com", "secreto123").rol == "estandar"

    repo.obtener_usuario_por_email.return_value = primero
    with pytest.raises(ConflictoError):
        auth.registrar("Dup", "admin@example.com", "secreto123")

    token, _ = auth.iniciar_sesion("admin@example.com", "secreto123")
    repo.obtener_usuario.return_value = primero
    assert auth.usuario_desde_token(token) is primero

    auth.cerrar_sesion(token)
    repo.revocar_token.assert_called_once()
    repo.token_revocado.return_value = True
    with pytest.raises(NoAutenticadoError, match="cerrada"):
        auth.usuario_desde_token(token)
    with pytest.raises(NoAutenticadoError):
        auth.iniciar_sesion("admin@example.com", "incorrecta")
    with pytest.raises(NoAutenticadoError, match="inválido"):
        auth.usuario_desde_token("token.falso.123")
