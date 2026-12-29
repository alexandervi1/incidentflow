# Backend IncidentFlow — FastAPI

Entrypoint: `uvicorn app.main:app` · Swagger: `http://localhost:8000/docs`

Las rutas **no** llevan prefijo `/api`. Desde el frontend se llaman como
`/api/...` y Nginx recorta el prefijo (`/api/incidencias` → `/incidencias`).

## Estructura (POO, RNF05)

| Archivo | Responsabilidad |
|---|---|
| `app/models.py` | Clases de dominio **Usuario** e **Incidencia** (+ historial y tokens) con sus validaciones |
| `app/servicios.py` | **GestorIncidencias** (RF03-RF10) y **ServicioAutenticacion** (RF01-RF02) |
| `app/repositorio.py` | Acceso a datos (SQLAlchemy); se reemplaza por mocks en pruebas |
| `app/rutas.py` | Endpoints REST |
| `app/config.py` | Variables de entorno por ambiente (DEV/TEST/PROD) |
| `app/main.py` | App, `/health`, `/metrics`, logs estructurados |

## Contrato de la API

Todas las rutas, salvo `/health`, `/metrics`, `/auth/registro` y `/auth/login`,
requieren el encabezado `Authorization: Bearer <access_token>`.

| Método | Ruta | RF | Cuerpo / parámetros | Respuestas |
|---|---|---|---|---|
| GET | `/health` | Monitoreo | — | 200 `{"status":"ok","database":"ok",...}` / 503 `{"status":"degraded","database":"error",...}` |
| GET | `/metrics` | Monitoreo | — | 200 solicitudes, errores, tiempo promedio |
| POST | `/auth/registro` | RF01 | `{nombre, email, password}` | 201 usuario / 409 correo repetido / 422 |
| POST | `/auth/login` | RF02 | `{email, password}` | 200 `{access_token, token_type, usuario}` / 401 |
| POST | `/auth/logout` | RF02 | — | 200 (el token deja de servir) |
| GET | `/auth/me` | RF02 | — | 200 usuario actual |
| GET | `/usuarios` | RF06 | — | 200 lista (para el selector de responsable) |
| POST | `/incidencias` | RF03 | `{titulo, descripcion, prioridad, fecha_registro?}` | 201 / 422 |
| GET | `/incidencias` | RF04, RF08 | `?prioridad=&estado=&responsable_id=&q=&limite=50&desplazamiento=0` | 200 lista |
| GET | `/incidencias/{id}` | RF04 | — | 200 / 404 |
| PUT | `/incidencias/{id}` | RF05 | `{titulo?, descripcion?, prioridad?, fecha_resolucion?}` (sin `null`; campos desconocidos = 422) | 200 / 409 cerrada / 422 |
| PATCH | `/incidencias/{id}/estado` | RF07 | `{estado}` | 200 / 422 |
| PATCH | `/incidencias/{id}/asignar` | RF06 | `{responsable_id}` | 200 / 409 cerrada / 422 usuario inexistente |
| DELETE | `/incidencias/{id}` | Regla 6 | — | 204 / 403 no admin / 404 |
| GET | `/incidencias/{id}/historial` | RF09 | — | 200 lista de cambios |
| GET | `/indicadores` | RF10 | — | 200 totales por estado/prioridad, % resueltas, tiempo promedio |

Valores permitidos:
- `prioridad`: `baja`, `media`, `alta`, `critica` (también acepta `crítica`).
- `estado`: `pendiente`, `en_proceso`, `resuelta`, `cerrada`. Pasar de `cerrada` a otro estado = **reabrir**.

Los errores siempre vienen como `{"detail": "mensaje en español"}`, listo para mostrar en pantalla.

Los cuerpos de entrada rechazan campos desconocidos con 422 (un typo del frontend no se
ignora en silencio). `PUT` tampoco borra la fecha de resolución: se limpia sola al cambiar
de estado, p. ej. de `resuelta` a `en_proceso`.

**Rol admin:** el **primer usuario registrado** queda como `admin`; los siguientes son `estandar`.

## Reglas de negocio → dónde se validan

| Regla | Método | HTTP |
|---|---|---|
| 1. Sin título no se registra | `Incidencia.validar_titulo` | 422 |
| 2. Prioridad baja/media/alta/crítica | `Incidencia.validar_prioridad` | 422 |
| 3. Cerrada no se modifica sin reabrir | `Incidencia.asegurar_modificable` | 409 |
| 4. Solo se asigna a usuario registrado | `Incidencia.asignar` + `GestorIncidencias.asignar_responsable` | 422 |
| 5. Resolución no anterior al registro | `Incidencia.validar_fecha_resolucion` | 422 |
| 6. Solo admin elimina | `GestorIncidencias.eliminar_incidencia` | 403 |

## Ambientes

| | DEV | TEST | PROD |
|---|---|---|---|
| Archivo | `.env.dev` | `.env.test` (o la plantilla) | `.env` (desde `.env.prod.example`) |
| Cómo se inicia | `./scripts/run.sh dev` | `./scripts/test.sh` | `./scripts/run.sh prod` |
| Base de datos | PostgreSQL 16 en contenedor propio `incidentflow-db-dev` (localhost:5433, volumen `incidentflow_pgdata_dev`) | SQLite en memoria (aislada) | PostgreSQL 16 en Docker Compose (volumen `pgdata`) |
| DEBUG / logs | `true` / nivel DEBUG | `false` | `false` / nivel INFO |
| Recarga automática | Sí (`--reload`) | No | No |
| Duración del token | 480 min | 15 min | 60 min |

**PROD es estricto:** `cargar_settings()` lanza `RuntimeError` al arrancar si falta
`SECRET_KEY` (o es la de desarrollo), si `DB_PASSWORD` sigue siendo el valor de ejemplo o
si no hay destino PostgreSQL. Así un contenedor de PROD no puede quedarse en SQLite con la
clave pública por un `.env` incompleto.

**PostgreSQL en DEV:** `./scripts/run.sh dev` crea (o reinicia) el contenedor
`incidentflow-db-dev` con PostgreSQL 16, espera a que acepte conexiones y luego inicia
uvicorn. Usa su propio volumen, así los datos de DEV nunca se mezclan con los de PROD, y
no requiere cambios en `compose.yaml`. Sin Docker, se puede descomentar
`DATABASE_URL=sqlite:///./incidentflow-dev.db` en `.env.dev`.

**`.env` de PROD:** la primera vez, `./scripts/run.sh prod` lo crea con `DB_PASSWORD` y
`SECRET_KEY` aleatorias. Si encuentra un `.env` con los valores de ejemplo se detiene y
explica cómo regenerarlo.
