"""Endpoints REST. Sin prefijo /api: Nginx recorta /api/ antes de reenviar."""

from fastapi import APIRouter, Depends, Query, Response, status

from .dependencias import get_auth, get_gestor, get_token, get_usuario_actual
from .models import Usuario
from .schemas import (
    AsignacionIn,
    EstadoIn,
    HistorialOut,
    IncidenciaActualizarIn,
    IncidenciaCrearIn,
    IncidenciaOut,
    LoginIn,
    MensajeOut,
    RegistroUsuarioIn,
    TokenOut,
    UsuarioOut,
)
from .servicios import GestorIncidencias, ServicioAutenticacion

router_auth = APIRouter(prefix="/auth", tags=["Autenticación (RF01, RF02)"])
router_usuarios = APIRouter(prefix="/usuarios", tags=["Usuarios"])
router_incidencias = APIRouter(prefix="/incidencias", tags=["Incidencias (RF03-RF09)"])
router_indicadores = APIRouter(prefix="/indicadores", tags=["Indicadores (RF10)"])


# ---------------- Autenticación ----------------
@router_auth.post("/registro", response_model=UsuarioOut, status_code=status.HTTP_201_CREATED)
def registrar(datos: RegistroUsuarioIn, auth: ServicioAutenticacion = Depends(get_auth)):
    return auth.registrar(datos.nombre, datos.email, datos.password)


@router_auth.post("/login", response_model=TokenOut)
def login(datos: LoginIn, auth: ServicioAutenticacion = Depends(get_auth)):
    token, usuario = auth.iniciar_sesion(datos.email, datos.password)
    return TokenOut(access_token=token, usuario=UsuarioOut.model_validate(usuario))


@router_auth.post("/logout", response_model=MensajeOut)
def logout(token: str = Depends(get_token), auth: ServicioAutenticacion = Depends(get_auth)):
    auth.cerrar_sesion(token)
    return MensajeOut(detail="Sesión cerrada correctamente")


@router_auth.get("/me", response_model=UsuarioOut)
def usuario_actual(usuario: Usuario = Depends(get_usuario_actual)):
    return usuario


# ---------------- Usuarios ----------------
@router_usuarios.get("", response_model=list[UsuarioOut])
def listar_usuarios(
    _: Usuario = Depends(get_usuario_actual), gestor: GestorIncidencias = Depends(get_gestor)
):
    return gestor.repo.listar_usuarios()


# ---------------- Incidencias ----------------
@router_incidencias.post("", response_model=IncidenciaOut, status_code=status.HTTP_201_CREATED)
def crear_incidencia(
    datos: IncidenciaCrearIn,
    usuario: Usuario = Depends(get_usuario_actual),
    gestor: GestorIncidencias = Depends(get_gestor),
):
    return gestor.crear_incidencia(
        usuario, datos.titulo, datos.descripcion, datos.prioridad, datos.fecha_registro
    )


@router_incidencias.get("", response_model=list[IncidenciaOut])
def listar_incidencias(
    prioridad: str | None = Query(default=None, description="baja, media, alta, critica"),
    estado: str | None = Query(default=None, description="pendiente, en_proceso, resuelta, cerrada"),
    responsable_id: int | None = None,
    q: str | None = Query(default=None, description="Texto a buscar en título o descripción"),
    limite: int = Query(default=50, ge=1, le=200),
    desplazamiento: int = Query(default=0, ge=0),
    _: Usuario = Depends(get_usuario_actual),
    gestor: GestorIncidencias = Depends(get_gestor),
):
    return gestor.listar_incidencias(prioridad, estado, responsable_id, q, limite, desplazamiento)


@router_incidencias.get("/{incidencia_id}", response_model=IncidenciaOut)
def obtener_incidencia(
    incidencia_id: int,
    _: Usuario = Depends(get_usuario_actual),
    gestor: GestorIncidencias = Depends(get_gestor),
):
    return gestor.obtener_incidencia(incidencia_id)


@router_incidencias.put("/{incidencia_id}", response_model=IncidenciaOut)
def actualizar_incidencia(
    incidencia_id: int,
    datos: IncidenciaActualizarIn,
    usuario: Usuario = Depends(get_usuario_actual),
    gestor: GestorIncidencias = Depends(get_gestor),
):
    return gestor.actualizar_incidencia(incidencia_id, usuario, **datos.model_dump(exclude_unset=True))


@router_incidencias.patch("/{incidencia_id}/estado", response_model=IncidenciaOut)
def cambiar_estado(
    incidencia_id: int,
    datos: EstadoIn,
    usuario: Usuario = Depends(get_usuario_actual),
    gestor: GestorIncidencias = Depends(get_gestor),
):
    return gestor.cambiar_estado(incidencia_id, usuario, datos.estado)


@router_incidencias.patch("/{incidencia_id}/asignar", response_model=IncidenciaOut)
def asignar_responsable(
    incidencia_id: int,
    datos: AsignacionIn,
    usuario: Usuario = Depends(get_usuario_actual),
    gestor: GestorIncidencias = Depends(get_gestor),
):
    return gestor.asignar_responsable(incidencia_id, usuario, datos.responsable_id)


@router_incidencias.delete("/{incidencia_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_incidencia(
    incidencia_id: int,
    usuario: Usuario = Depends(get_usuario_actual),
    gestor: GestorIncidencias = Depends(get_gestor),
):
    gestor.eliminar_incidencia(incidencia_id, usuario)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router_incidencias.get("/{incidencia_id}/historial", response_model=list[HistorialOut])
def historial(
    incidencia_id: int,
    _: Usuario = Depends(get_usuario_actual),
    gestor: GestorIncidencias = Depends(get_gestor),
):
    return gestor.obtener_historial(incidencia_id)


# ---------------- Indicadores ----------------
@router_indicadores.get("")
def indicadores(_: Usuario = Depends(get_usuario_actual), gestor: GestorIncidencias = Depends(get_gestor)):
    return gestor.calcular_indicadores()
