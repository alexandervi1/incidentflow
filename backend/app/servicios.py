"""Lógica de negocio: GestorIncidencias (RF03-RF10) y ServicioAutenticacion (RF01-RF02)."""

import uuid
from datetime import datetime, timedelta, timezone

import jwt

from .config import Settings
from .errores import (
    ConflictoError,
    NoAutenticadoError,
    NoEncontradoError,
    PermisoDenegadoError,
    ReglaNegocioError,
)
from .models import ESTADOS, PRIORIDADES, Incidencia, RegistroHistorial, Usuario


def _formato(valor) -> str:
    if isinstance(valor, datetime):
        return valor.isoformat(timespec="seconds")
    return str(valor) if valor not in (None, "") else "—"


class GestorIncidencias:
    def __init__(self, repositorio):
        self.repo = repositorio

    def _registrar(self, incidencia_id: int, usuario: Usuario, accion: str, detalle: str = ""):
        self.repo.agregar_historial(
            RegistroHistorial(incidencia_id, getattr(usuario, "id", None), accion, detalle)
        )

    # RF03
    def crear_incidencia(
        self,
        usuario: Usuario,
        titulo: str,
        descripcion: str = "",
        prioridad: str = "media",
        fecha_registro: datetime | None = None,
    ) -> Incidencia:
        incidencia = Incidencia(titulo, descripcion, prioridad, fecha_registro, usuario.id)
        incidencia = self.repo.guardar(incidencia)
        self._registrar(incidencia.id, usuario, "creacion", f"Incidencia creada: {incidencia.titulo}")
        return incidencia

    # RF04
    def obtener_incidencia(self, incidencia_id: int) -> Incidencia:
        incidencia = self.repo.obtener_incidencia(incidencia_id)
        if incidencia is None:
            raise NoEncontradoError(f"No existe la incidencia con id {incidencia_id}")
        return incidencia

    # RF04 + RF08
    def listar_incidencias(
        self,
        prioridad: str | None = None,
        estado: str | None = None,
        responsable_id: int | None = None,
        texto: str | None = None,
        limite: int = 50,
        desplazamiento: int = 0,
    ) -> list[Incidencia]:
        if prioridad:
            prioridad = Incidencia.validar_prioridad(prioridad)
        if estado and estado not in ESTADOS:
            raise ReglaNegocioError(f"Estado inválido. Valores permitidos: {', '.join(ESTADOS)}")
        return self.repo.listar_incidencias(prioridad, estado, responsable_id, texto, limite, desplazamiento)

    # RF05
    def actualizar_incidencia(self, incidencia_id: int, usuario: Usuario, **campos) -> Incidencia:
        incidencia = self.obtener_incidencia(incidencia_id)
        cambios = incidencia.actualizar(**campos)
        if cambios:
            incidencia = self.repo.guardar(incidencia)
            for campo, (anterior, nuevo) in cambios.items():
                self._registrar(
                    incidencia.id,
                    usuario,
                    "actualizacion",
                    f"{campo}: {_formato(anterior)} -> {_formato(nuevo)}",
                )
        return incidencia

    # RF07
    def cambiar_estado(self, incidencia_id: int, usuario: Usuario, nuevo_estado: str) -> Incidencia:
        incidencia = self.obtener_incidencia(incidencia_id)
        anterior, nuevo = incidencia.cambiar_estado(nuevo_estado)
        incidencia = self.repo.guardar(incidencia)
        accion = "reapertura" if anterior == "cerrada" else "cambio_estado"
        self._registrar(incidencia.id, usuario, accion, f"estado: {anterior} -> {nuevo}")
        return incidencia

    # RF06
    def asignar_responsable(self, incidencia_id: int, usuario: Usuario, responsable_id: int) -> Incidencia:
        incidencia = self.obtener_incidencia(incidencia_id)
        responsable = self.repo.obtener_usuario(responsable_id)
        anterior, nuevo = incidencia.asignar(responsable)
        incidencia = self.repo.guardar(incidencia)
        self._registrar(
            incidencia.id,
            usuario,
            "asignacion",
            f"responsable: {_formato(anterior)} -> {nuevo} ({responsable.nombre})",
        )
        return incidencia

    # Regla 6
    def eliminar_incidencia(self, incidencia_id: int, usuario: Usuario) -> None:
        if not usuario.es_admin:
            raise PermisoDenegadoError("Solo un usuario administrador puede eliminar incidencias")
        incidencia = self.obtener_incidencia(incidencia_id)
        self.repo.eliminar(incidencia)

    # RF09
    def obtener_historial(self, incidencia_id: int) -> list[RegistroHistorial]:
        self.obtener_incidencia(incidencia_id)
        return self.repo.listar_historial(incidencia_id)

    # RF10
    def calcular_indicadores(self) -> dict:
        incidencias = self.repo.todas_las_incidencias()
        por_estado = {estado: 0 for estado in ESTADOS}
        por_prioridad = {prioridad: 0 for prioridad in PRIORIDADES}
        horas_resolucion = []
        sin_asignar = 0
        for inc in incidencias:
            por_estado[inc.estado] = por_estado.get(inc.estado, 0) + 1
            por_prioridad[inc.prioridad] = por_prioridad.get(inc.prioridad, 0) + 1
            if inc.responsable_id is None:
                sin_asignar += 1
            if inc.estado in ("resuelta", "cerrada") and inc.fecha_resolucion is not None:
                delta = inc.fecha_resolucion - inc.fecha_registro
                horas_resolucion.append(delta.total_seconds() / 3600)
        total = len(incidencias)
        resueltas = por_estado["resuelta"] + por_estado["cerrada"]
        return {
            "total": total,
            "por_estado": por_estado,
            "por_prioridad": por_prioridad,
            "sin_asignar": sin_asignar,
            "porcentaje_resueltas": round(resueltas * 100 / total, 2) if total else 0.0,
            "tiempo_promedio_resolucion_horas": (
                round(sum(horas_resolucion) / len(horas_resolucion), 2) if horas_resolucion else None
            ),
        }


class ServicioAutenticacion:
    ALGORITMO = "HS256"

    def __init__(self, repositorio, settings: Settings):
        self.repo = repositorio
        self.settings = settings

    # RF01
    def registrar(self, nombre: str, email: str, password: str) -> Usuario:
        if self.repo.obtener_usuario_por_email(email or ""):
            raise ConflictoError("Ya existe un usuario registrado con ese correo")
        # El primer usuario registrado queda como administrador.
        rol = "admin" if self.repo.contar_usuarios() == 0 else "estandar"
        return self.repo.guardar(Usuario(nombre, email, password, rol))

    # RF02 - login
    def iniciar_sesion(self, email: str, password: str) -> tuple[str, Usuario]:
        usuario = self.repo.obtener_usuario_por_email(email or "")
        if usuario is None or not usuario.verificar_password(password):
            raise NoAutenticadoError("Correo o contraseña incorrectos")
        return self.generar_token(usuario), usuario

    def generar_token(self, usuario: Usuario) -> str:
        expira = datetime.now(timezone.utc) + timedelta(minutes=self.settings.token_expire_minutes)
        datos = {"sub": str(usuario.id), "rol": usuario.rol, "jti": uuid.uuid4().hex, "exp": expira}
        return jwt.encode(datos, self.settings.secret_key, algorithm=self.ALGORITMO)

    def _decodificar(self, token: str) -> dict:
        try:
            return jwt.decode(token, self.settings.secret_key, algorithms=[self.ALGORITMO])
        except jwt.ExpiredSignatureError as exc:
            raise NoAutenticadoError("La sesión expiró; inicie sesión nuevamente") from exc
        except jwt.InvalidTokenError as exc:
            raise NoAutenticadoError("Token inválido") from exc

    def usuario_desde_token(self, token: str) -> Usuario:
        datos = self._decodificar(token)
        if self.repo.token_revocado(datos["jti"]):
            raise NoAutenticadoError("La sesión fue cerrada; inicie sesión nuevamente")
        usuario = self.repo.obtener_usuario(int(datos["sub"]))
        if usuario is None:
            raise NoAutenticadoError("El usuario del token ya no existe")
        return usuario

    # RF02 - logout
    def cerrar_sesion(self, token: str) -> None:
        datos = self._decodificar(token)
        self.repo.revocar_token(datos["jti"])
