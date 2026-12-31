"""Clases de dominio (POO) mapeadas a tablas con SQLAlchemy.

- Usuario: datos, rol y hash seguro de contraseña (RNF03).
- Incidencia: validaciones propias, estados, prioridades y fechas (reglas 1, 2, 3, 5).
- RegistroHistorial: cambios relevantes de una incidencia (RF09).
- TokenRevocado: tokens invalidados al cerrar sesión (RF02).
"""

import re
import unicodedata
from datetime import datetime, timedelta, timezone

import bcrypt
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base
from .errores import IncidenciaCerradaError, ReglaNegocioError

PRIORIDADES = ("baja", "media", "alta", "critica")
ESTADOS = ("pendiente", "en_proceso", "resuelta", "cerrada")
ROLES = ("admin", "estandar")
PATRON_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
LONGITUD_MAX_TITULO = 200
LONGITUD_MIN_PASSWORD = 6
TOLERANCIA_RELOJ = timedelta(minutes=5)
SIN_CAMBIO = object()


def ahora() -> datetime:
    """Fecha actual en UTC sin zona (igual en SQLite y PostgreSQL)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def normalizar_fecha(fecha: datetime | None) -> datetime | None:
    if fecha is None:
        return None
    if fecha.tzinfo is not None:
        fecha = fecha.astimezone(timezone.utc).replace(tzinfo=None)
    return fecha


def _sin_tildes(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    rol: Mapped[str] = mapped_column(String(20), default="estandar")
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=ahora)

    def __init__(self, nombre: str, email: str, password: str, rol: str = "estandar"):
        nombre = (nombre or "").strip()
        if not nombre:
            raise ReglaNegocioError("El nombre del usuario es obligatorio")
        email = (email or "").strip().lower()
        if not PATRON_EMAIL.match(email):
            raise ReglaNegocioError("El correo electrónico no es válido")
        if rol not in ROLES:
            raise ReglaNegocioError(f"Rol inválido. Valores permitidos: {', '.join(ROLES)}")
        self.nombre = nombre
        self.email = email
        self.rol = rol
        self.creado_en = ahora()
        self.establecer_password(password)

    def establecer_password(self, password: str) -> None:
        if not password or len(password) < LONGITUD_MIN_PASSWORD:
            raise ReglaNegocioError(f"La contraseña debe tener al menos {LONGITUD_MIN_PASSWORD} caracteres")
        self.password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def verificar_password(self, password: str) -> bool:
        if not password:
            return False
        return bcrypt.checkpw(password.encode("utf-8"), self.password_hash.encode("utf-8"))

    @property
    def es_admin(self) -> bool:
        return self.rol == "admin"


class Incidencia(Base):
    __tablename__ = "incidencias"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    titulo: Mapped[str] = mapped_column(String(LONGITUD_MAX_TITULO))
    descripcion: Mapped[str] = mapped_column(Text, default="")
    prioridad: Mapped[str] = mapped_column(String(20), index=True)
    estado: Mapped[str] = mapped_column(String(20), index=True, default="pendiente")
    fecha_registro: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    fecha_resolucion: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    creador_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"), nullable=True)
    responsable_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"), nullable=True, index=True)

    responsable: Mapped[Usuario | None] = relationship(foreign_keys=[responsable_id])
    historial: Mapped[list["RegistroHistorial"]] = relationship(
        back_populates="incidencia",
        cascade="all, delete-orphan",
        order_by="RegistroHistorial.id",
    )

    def __init__(
        self,
        titulo: str,
        descripcion: str = "",
        prioridad: str = "media",
        fecha_registro: datetime | None = None,
        creador_id: int | None = None,
    ):
        self.titulo = self.validar_titulo(titulo)
        self.descripcion = (descripcion or "").strip()
        self.prioridad = self.validar_prioridad(prioridad)
        self.estado = "pendiente"
        registro = normalizar_fecha(fecha_registro) or ahora()
        if registro > ahora() + TOLERANCIA_RELOJ:
            raise ReglaNegocioError("La fecha de registro no puede ser futura")
        self.fecha_registro = registro
        self.fecha_resolucion = None
        self.creador_id = creador_id
        self.responsable_id = None

    # ---------- Validaciones (reglas 1 y 2) ----------
    @staticmethod
    def validar_titulo(titulo: str | None) -> str:
        titulo = (titulo or "").strip()
        if not titulo:
            raise ReglaNegocioError("No se permite registrar una incidencia sin título")
        if len(titulo) > LONGITUD_MAX_TITULO:
            raise ReglaNegocioError(f"El título no puede superar {LONGITUD_MAX_TITULO} caracteres")
        return titulo

    @staticmethod
    def validar_prioridad(prioridad: str | None) -> str:
        valor = _sin_tildes((prioridad or "").strip().lower())
        if valor not in PRIORIDADES:
            raise ReglaNegocioError("La prioridad debe ser baja, media, alta o crítica")
        return valor

    # ---------- Estado del objeto ----------
    @property
    def cerrada(self) -> bool:
        return self.estado == "cerrada"

    def asegurar_modificable(self) -> None:
        """Regla 3: una incidencia cerrada no puede modificarse sin reabrirla."""
        if self.cerrada:
            raise IncidenciaCerradaError("La incidencia está cerrada; debe reabrirse antes de modificarla")

    def actualizar(
        self,
        titulo: str | None = None,
        descripcion: str | None = None,
        prioridad: str | None = None,
        fecha_resolucion: datetime | None | object = SIN_CAMBIO,
    ) -> dict:
        """Modifica los campos enviados y devuelve {campo: (anterior, nuevo)}.

        `fecha_resolucion=None` explícito no borra la fecha: la fecha de resolución
        solo cambia con las transiciones de estado (PATCH /incidencias/{id}/estado).
        """
        self.asegurar_modificable()
        cambios: dict = {}
        nuevos = {}
        if titulo is not None:
            nuevos["titulo"] = self.validar_titulo(titulo)
        if descripcion is not None:
            nuevos["descripcion"] = descripcion.strip()
        if prioridad is not None:
            nuevos["prioridad"] = self.validar_prioridad(prioridad)
        if fecha_resolucion is not SIN_CAMBIO:
            if fecha_resolucion is None:
                raise ReglaNegocioError(
                    "La fecha de resolución no se puede borrar; "
                    "cambie el estado con PATCH /incidencias/{id}/estado"
                )
            nuevos["fecha_resolucion"] = self.validar_fecha_resolucion(fecha_resolucion)
        for campo, valor in nuevos.items():
            anterior = getattr(self, campo)
            if anterior != valor:
                setattr(self, campo, valor)
                cambios[campo] = (anterior, valor)
        return cambios

    def validar_fecha_resolucion(self, fecha: datetime) -> datetime:
        """Regla 5: la resolución no puede ser anterior al registro."""
        fecha = normalizar_fecha(fecha)
        if fecha < self.fecha_registro:
            raise ReglaNegocioError("La fecha de resolución no puede ser anterior a la fecha de registro")
        return fecha

    def cambiar_estado(self, nuevo_estado: str) -> tuple[str, str]:
        """RF07. Salir de 'cerrada' equivale a reabrir la incidencia."""
        nuevo_estado = (nuevo_estado or "").strip().lower()
        if nuevo_estado not in ESTADOS:
            raise ReglaNegocioError(f"Estado inválido. Valores permitidos: {', '.join(ESTADOS)}")
        anterior = self.estado
        if nuevo_estado == anterior:
            raise ReglaNegocioError(f"La incidencia ya está en estado '{anterior}'")

        if nuevo_estado in ("resuelta", "cerrada"):
            if self.fecha_resolucion is None:
                self.fecha_resolucion = self.validar_fecha_resolucion(ahora())
        else:
            self.fecha_resolucion = None

        self.estado = nuevo_estado
        return anterior, nuevo_estado

    def asignar(self, usuario: Usuario | None) -> tuple[int | None, int]:
        """Regla 4: solo puede asignarse a un usuario registrado."""
        self.asegurar_modificable()
        if usuario is None or getattr(usuario, "id", None) is None:
            raise ReglaNegocioError("Una incidencia solo puede asignarse a un usuario registrado")
        anterior = self.responsable_id
        self.responsable_id = usuario.id
        return anterior, usuario.id


class RegistroHistorial(Base):
    __tablename__ = "historial"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    incidencia_id: Mapped[int] = mapped_column(ForeignKey("incidencias.id", ondelete="CASCADE"), index=True)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"), nullable=True)
    accion: Mapped[str] = mapped_column(String(40))
    detalle: Mapped[str] = mapped_column(Text, default="")
    fecha: Mapped[datetime] = mapped_column(DateTime, default=ahora)

    incidencia: Mapped[Incidencia] = relationship(back_populates="historial")

    def __init__(self, incidencia_id: int, usuario_id: int | None, accion: str, detalle: str = ""):
        self.incidencia_id = incidencia_id
        self.usuario_id = usuario_id
        self.accion = accion
        self.detalle = detalle
        self.fecha = ahora()


class TokenRevocado(Base):
    __tablename__ = "tokens_revocados"

    jti: Mapped[str] = mapped_column(String(64), primary_key=True)
    revocado_en: Mapped[datetime] = mapped_column(DateTime, default=ahora)
