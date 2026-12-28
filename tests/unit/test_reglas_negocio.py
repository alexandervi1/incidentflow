"""Pruebas UNITARIAS de las reglas de negocio (clases de dominio, sin BD).

Mapeo con la matriz de casos (CP-U01 ... CP-U08) de la Líder QA.
"""

from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from app.errores import IncidenciaCerradaError, PermisoDenegadoError, ReglaNegocioError
from app.models import Incidencia, Usuario, ahora
from app.servicios import GestorIncidencias


class RepoFalso:
    """Repositorio mínimo en memoria para probar la lógica sin base de datos."""

    def __init__(self, incidencias=None):
        self.incidencias = incidencias or []

    def todas_las_incidencias(self):
        return self.incidencias


# CP-U01 - RF03: registro válido de una incidencia
def test_cp_u01_registro_valido_de_incidencia():
    inc = Incidencia("Impresora sin red", "No imprime", "alta")
    assert inc.titulo == "Impresora sin red"
    assert inc.prioridad == "alta"
    assert inc.estado == "pendiente"
    assert inc.fecha_registro is not None
    assert inc.fecha_resolucion is None


# CP-U02 - Regla 1: rechazo de título vacío o solo espacios
@pytest.mark.parametrize("titulo", ["", "   ", None])
def test_cp_u02_rechaza_titulo_vacio(titulo):
    with pytest.raises(ReglaNegocioError, match="sin título"):
        Incidencia(titulo, "desc", "media")


# CP-U03 - Regla 2: prioridades válidas (incluye 'crítica' con tilde y mayúsculas)
@pytest.mark.parametrize(
    "entrada,esperado",
    [("baja", "baja"), ("MEDIA", "media"), ("alta", "alta"), ("crítica", "critica"), ("critica", "critica")],
)
def test_cp_u03_prioridades_validas(entrada, esperado):
    assert Incidencia.validar_prioridad(entrada) == esperado


# CP-U04 - Regla 2: prioridades inválidas
@pytest.mark.parametrize("prioridad", ["urgente", "", "1", None])
def test_cp_u04_prioridades_invalidas(prioridad):
    with pytest.raises(ReglaNegocioError, match="prioridad"):
        Incidencia("Título", "", prioridad)


# CP-U05 - RF07 + Regla 3: actualización de estados y bloqueo de cerradas
def test_cp_u05_cambio_de_estados_y_cerrada_no_modificable():
    inc = Incidencia("Fallo VPN", "", "media")
    inc.cambiar_estado("en_proceso")
    inc.cambiar_estado("resuelta")
    assert inc.fecha_resolucion is not None
    inc.cambiar_estado("cerrada")
    with pytest.raises(IncidenciaCerradaError):
        inc.actualizar(titulo="Nuevo título")
    # Reabrir permite volver a modificar
    inc.cambiar_estado("en_proceso")
    assert inc.fecha_resolucion is None
    assert inc.actualizar(titulo="Nuevo título") == {"titulo": ("Fallo VPN", "Nuevo título")}


def test_cp_u05b_estado_invalido_o_repetido():
    inc = Incidencia("Fallo VPN")
    with pytest.raises(ReglaNegocioError, match="Estado inválido"):
        inc.cambiar_estado("archivada")
    with pytest.raises(ReglaNegocioError, match="ya está"):
        inc.cambiar_estado("pendiente")


# CP-U06 - Regla 6: verificación de permisos al eliminar
def test_cp_u06_usuario_estandar_no_puede_eliminar():
    gestor = GestorIncidencias(repositorio=None)
    estandar = SimpleNamespace(es_admin=False)
    with pytest.raises(PermisoDenegadoError):
        gestor.eliminar_incidencia(1, estandar)


# CP-U07 - RF10: cálculo de indicadores
def test_cp_u07_calculo_de_indicadores():
    registro = datetime(2026, 12, 1, 8, 0, 0)
    a = Incidencia("A", "", "alta", registro)
    b = Incidencia("B", "", "baja", registro)
    c = Incidencia("C", "", "critica", registro)
    a.estado, a.fecha_resolucion, a.responsable_id = "resuelta", registro + timedelta(hours=4), 1
    b.estado, b.fecha_resolucion = "cerrada", registro + timedelta(hours=2)
    ind = GestorIncidencias(RepoFalso([a, b, c])).calcular_indicadores()
    assert ind["total"] == 3
    assert ind["por_estado"] == {"pendiente": 1, "en_proceso": 0, "resuelta": 1, "cerrada": 1}
    assert ind["por_prioridad"]["critica"] == 1
    assert ind["sin_asignar"] == 2
    assert ind["porcentaje_resueltas"] == 66.67
    assert ind["tiempo_promedio_resolucion_horas"] == 3.0


def test_cp_u07b_indicadores_sin_datos():
    ind = GestorIncidencias(RepoFalso([])).calcular_indicadores()
    assert ind["total"] == 0
    assert ind["porcentaje_resueltas"] == 0.0
    assert ind["tiempo_promedio_resolucion_horas"] is None


# CP-U08 - Regla 5: fecha de resolución no puede ser anterior al registro (valor límite)
def test_cp_u08_validacion_de_fechas():
    registro = datetime(2026, 12, 10, 12, 0, 0)
    inc = Incidencia("Disco lleno", "", "alta", registro)
    with pytest.raises(ReglaNegocioError, match="anterior"):
        inc.actualizar(fecha_resolucion=registro - timedelta(seconds=1))
    # Límite exacto: misma fecha que el registro sí es válida
    assert inc.actualizar(fecha_resolucion=registro)["fecha_resolucion"][1] == registro


# CP-U09 - Regla 4: reglas de asignación
def test_cp_u09_asignacion_solo_a_usuario_registrado():
    inc = Incidencia("Correo lento")
    with pytest.raises(ReglaNegocioError, match="usuario registrado"):
        inc.asignar(None)
    no_guardado = Usuario("Sin ID", "sinid@example.com", "secreto123")  # id = None
    with pytest.raises(ReglaNegocioError, match="usuario registrado"):
        inc.asignar(no_guardado)
    registrado = SimpleNamespace(id=7)
    assert inc.asignar(registrado) == (None, 7)


# CP-U10 - RNF03: contraseña almacenada con hash seguro
def test_cp_u10_password_con_hash_bcrypt():
    u = Usuario("Ana", "ANA@Example.com ", "secreto123")
    assert u.email == "ana@example.com"
    assert u.password_hash != "secreto123"
    assert u.password_hash.startswith("$2")
    assert u.verificar_password("secreto123")
    assert not u.verificar_password("otra")
    assert not u.verificar_password("")


# CP-U11 - RF03: la fecha de registro no puede ser futura (dato del cliente)
def test_cp_u11_fecha_de_registro_futura():
    with pytest.raises(ReglaNegocioError, match="futura"):
        Incidencia("Servidor mañana", "", "media", ahora() + timedelta(days=1))


# CP-U12 - RF05: PUT no borra la fecha de resolución; solo la cambia el estado
def test_cp_u12_put_no_borra_fecha_resolucion():
    inc = Incidencia("Disco lleno", "", "alta")
    inc.cambiar_estado("resuelta")
    fecha = inc.fecha_resolucion
    with pytest.raises(ReglaNegocioError, match="no se puede borrar"):
        inc.actualizar(fecha_resolucion=None)
    assert inc.fecha_resolucion == fecha


@pytest.mark.parametrize(
    "nombre,email,password,rol",
    [
        ("", "a@b.com", "secreto123", "estandar"),
        ("Ana", "correo-invalido", "secreto123", "estandar"),
        ("Ana", "a@b.com", "123", "estandar"),
        ("Ana", "a@b.com", "secreto123", "superusuario"),
    ],
)
def test_cp_u10b_validaciones_de_usuario(nombre, email, password, rol):
    with pytest.raises(ReglaNegocioError):
        Usuario(nombre, email, password, rol)


def test_cp_u07c_promedio_ignora_fechas_de_incidencias_no_resueltas():
    registro = datetime(2026, 12, 1, 8, 0, 0)
    pendiente = Incidencia("Pendiente con fecha", "", "media", registro)
    pendiente.fecha_resolucion = registro + timedelta(hours=10)  # fijada por PUT, sigue pendiente
    ind = GestorIncidencias(RepoFalso([pendiente])).calcular_indicadores()
    assert ind["porcentaje_resueltas"] == 0.0
    assert ind["tiempo_promedio_resolucion_horas"] is None
