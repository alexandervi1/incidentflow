"""Contratos JSON de entrada y salida (se muestran en Swagger /docs).

Las reglas de negocio se validan en las clases de dominio, no aquí, para que
cada regla tenga una sola fuente de verdad y se pueda probar de forma unitaria.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EntradaIn(BaseModel):
    """Cuerpos de entrada: un campo desconocido (typo) es 422, no un cambio silencioso."""

    model_config = ConfigDict(extra="forbid")


class RegistroUsuarioIn(EntradaIn):
    nombre: str = Field(examples=["Ana Pérez"])
    email: str = Field(examples=["ana@example.com"])
    password: str = Field(examples=["secreto123"])


class LoginIn(EntradaIn):
    email: str = Field(examples=["ana@example.com"])
    password: str = Field(examples=["secreto123"])


class UsuarioOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    email: str
    rol: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: UsuarioOut


class IncidenciaCrearIn(EntradaIn):
    titulo: str | None = Field(default=None, examples=["Servidor de correo caído"])
    descripcion: str = Field(default="", examples=["No se pueden enviar correos desde las 9:00"])
    prioridad: str = Field(default="media", examples=["alta"])
    fecha_registro: datetime | None = Field(
        default=None, description="Opcional. Si no se envía se usa la fecha actual (UTC)."
    )


class IncidenciaActualizarIn(EntradaIn):
    titulo: str | None = None
    descripcion: str | None = None
    prioridad: str | None = None
    fecha_resolucion: datetime | None = None


class EstadoIn(EntradaIn):
    estado: str = Field(examples=["en_proceso"])


class AsignacionIn(EntradaIn):
    responsable_id: int = Field(examples=[2])


class IncidenciaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    titulo: str
    descripcion: str
    prioridad: str
    estado: str
    fecha_registro: datetime
    fecha_resolucion: datetime | None
    creador_id: int | None
    responsable_id: int | None


class HistorialOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    incidencia_id: int
    usuario_id: int | None
    accion: str
    detalle: str
    fecha: datetime


class MensajeOut(BaseModel):
    detail: str
