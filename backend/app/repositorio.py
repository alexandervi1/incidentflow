"""Acceso a datos. GestorIncidencias depende de esta interfaz, lo que permite
reemplazarla por un mock en las pruebas de software orientado a objetos.

El repositorio no confirma transacciones: `get_db` hace un único commit por
solicitud, de modo que crear una incidencia y su historial es atómico."""

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .models import Incidencia, RegistroHistorial, TokenRevocado, Usuario


class RepositorioSQL:
    def __init__(self, db: Session):
        self.db = db

    # ---------- Persistencia genérica ----------
    def guardar(self, objeto):
        self.db.add(objeto)
        self.db.flush()
        self.db.refresh(objeto)
        return objeto

    def eliminar(self, objeto) -> None:
        self.db.delete(objeto)
        self.db.flush()

    # ---------- Usuarios ----------
    def obtener_usuario(self, usuario_id: int) -> Usuario | None:
        return self.db.get(Usuario, usuario_id)

    def obtener_usuario_por_email(self, email: str) -> Usuario | None:
        return self.db.scalar(select(Usuario).where(Usuario.email == email.strip().lower()))

    def listar_usuarios(self) -> list[Usuario]:
        return list(self.db.scalars(select(Usuario).order_by(Usuario.id)))

    def contar_usuarios(self) -> int:
        return self.db.scalar(select(func.count(Usuario.id))) or 0

    # ---------- Incidencias ----------
    def obtener_incidencia(self, incidencia_id: int) -> Incidencia | None:
        return self.db.get(Incidencia, incidencia_id)

    def listar_incidencias(
        self,
        prioridad: str | None = None,
        estado: str | None = None,
        responsable_id: int | None = None,
        texto: str | None = None,
        limite: int = 50,
        desplazamiento: int = 0,
    ) -> list[Incidencia]:
        consulta = select(Incidencia)
        if prioridad:
            consulta = consulta.where(Incidencia.prioridad == prioridad)
        if estado:
            consulta = consulta.where(Incidencia.estado == estado)
        if responsable_id is not None:
            consulta = consulta.where(Incidencia.responsable_id == responsable_id)
        if texto:
            patron = f"%{texto.strip()}%"
            consulta = consulta.where(
                or_(Incidencia.titulo.ilike(patron), Incidencia.descripcion.ilike(patron))
            )
        consulta = consulta.order_by(Incidencia.id.desc()).limit(limite).offset(desplazamiento)
        return list(self.db.scalars(consulta))

    def todas_las_incidencias(self) -> list[Incidencia]:
        return list(self.db.scalars(select(Incidencia)))

    # ---------- Historial ----------
    def agregar_historial(self, registro: RegistroHistorial) -> RegistroHistorial:
        return self.guardar(registro)

    def listar_historial(self, incidencia_id: int) -> list[RegistroHistorial]:
        consulta = (
            select(RegistroHistorial)
            .where(RegistroHistorial.incidencia_id == incidencia_id)
            .order_by(RegistroHistorial.id)
        )
        return list(self.db.scalars(consulta))

    # ---------- Tokens (logout) ----------
    def revocar_token(self, jti: str) -> None:
        if not self.token_revocado(jti):
            self.guardar(TokenRevocado(jti=jti))

    def token_revocado(self, jti: str) -> bool:
        return self.db.get(TokenRevocado, jti) is not None
