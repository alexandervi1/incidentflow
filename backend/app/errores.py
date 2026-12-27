"""Excepciones de dominio. Cada una sabe qué código HTTP le corresponde."""


class IncidentFlowError(Exception):
    codigo_http = 400

    def __init__(self, mensaje: str):
        super().__init__(mensaje)
        self.mensaje = mensaje


class ReglaNegocioError(IncidentFlowError):
    """Violación de una regla de negocio (título, prioridad, fechas, asignación)."""

    codigo_http = 422


class IncidenciaCerradaError(IncidentFlowError):
    """Regla 3: una incidencia cerrada no puede modificarse sin reabrirla."""

    codigo_http = 409


class ConflictoError(IncidentFlowError):
    codigo_http = 409


class NoEncontradoError(IncidentFlowError):
    codigo_http = 404


class PermisoDenegadoError(IncidentFlowError):
    """Regla 6: usuarios sin permisos administrativos no pueden eliminar."""

    codigo_http = 403


class NoAutenticadoError(IncidentFlowError):
    codigo_http = 401
