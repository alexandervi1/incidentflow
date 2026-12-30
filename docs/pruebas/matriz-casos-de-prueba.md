# Matriz de casos de prueba y trazabilidad — IncidentFlow (Anexo B)

**Responsable:** Karina Elizabeth Moreno Cadena · **Fecha:** 29/12/2026 · **Versión:** 1.0 (borrador de planificación).

33 casos: 13 unitarios, 6 de integración, 5 de sistema, 4 negativos/límite y 5 de POO. La cantidad de filas representa casos documentados, no el número de pruebas parametrizadas que ejecuta pytest. Todos los IDs y resultados esperados de unitarias, integración y POO se basan en la sección 10 del aporte de Kevin; los casos de sistema y negativos son propuestas derivadas de RF y reglas. RNF07 aplica a todas las filas. La columna de resultado obtenido se completa con fecha, commit, ejecución y ruta de evidencia; no se atribuyen como propios los resultados reportados por compañeros.

Estados: Pendiente (sin ejecución propia), Bloqueado (falta precondición), Aprobado o Fallido (solo después de ejecutar). Los tokens y usuarios usados son ficticios y no se copian en evidencias.

## Unitarias (13)

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-U01 | RF03 | Crear incidencia válida | Dominio disponible | Título, descripción, prioridad media | Crear instancia de Incidencia | Incidencia creada, estado pendiente | — | Pendiente |
| CP-U02 | RF03, Regla 1 | Rechazar título inválido | Dominio disponible | Título vacío, espacios y nulo | Invocar validación para cada dato | Se rechaza cada título inválido | — | Pendiente |
| CP-U03 | RF03, Regla 2 | Aceptar prioridades válidas | Dominio disponible | baja, media, alta, critica/crítica y mayúsculas | Validar cada prioridad | Valores aceptados conforme a regla | — | Pendiente |
| CP-U04 | RF03, Regla 2 | Rechazar prioridad inválida | Dominio disponible | urgente, vacío, 1 y nulo | Validar cada prioridad | Se produce error de validación | — | Pendiente |
| CP-U05 | RF05, RF07, Regla 3 | Proteger incidencia cerrada | Incidencia disponible | Estado cerrada; título nuevo | Intentar editar; reabrir y editar | Edición bloqueada hasta reapertura | — | Pendiente |
| CP-U06 | Regla 6, RNF03 | Impedir eliminación por rol estándar | Incidencia y usuario estándar | Rol estandar | Invocar eliminación | Operación denegada, no elimina | — | Pendiente |
| CP-U07 | RF10 | Calcular indicadores | Conjunto controlado de incidencias | Estados, prioridades y tiempos conocidos | Calcular indicadores y comparar con cálculo manual | Totales, porcentaje y promedio correctos | — | Pendiente |
| CP-U07c | RF10 | Excluir no resueltas del promedio de resolución | Conjunto controlado | Incidencias pendientes, resueltas y cerradas | Calcular tiempo promedio | Solo resueltas y cerradas aportan al promedio | — | Pendiente |
| CP-U08 | RF05, Regla 5 | Validar límite de resolución | Fecha de registro fija t | t-1 segundo, t | Validar ambas fechas | Se rechaza anterior; se acepta igualdad | — | Pendiente |
| CP-U09 | RF06, Regla 4 | Rechazar responsable inválido | Incidencia modificable | Usuario nulo o no guardado | Invocar asignación | Error de validación; no asigna | — | Pendiente |
| CP-U10 | RF01, RNF03 | Verificar hash de contraseña | Servicio de autenticación disponible | Contraseña ficticia válida | Generar hash y comprobar con contraseña original | Hash bcrypt distinto del texto; verificación correcta | — | Pendiente |
| CP-U11 | RF03 | Rechazar registro futuro | Reloj conocido | Fecha de registro posterior a ahora | Crear incidencia con fecha futura | Se rechaza la fecha futura | — | Pendiente |
| CP-U12 | RF05 | Evitar borrado explícito de fecha por PUT | Incidencia con fecha de resolución | fecha_resolucion: null | Enviar PUT de prueba con null | 422; fecha no eliminada | — | Pendiente |

## Integración (6)

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-I01 | RNF01 | Verificar conexión y esquema | PostgreSQL 16 de pruebas arriba | GET /health | Crear esquema de pruebas y consultar health | 200; database ok | — | Pendiente |
| CP-I02 | RF03, RF09 | Persistir incidencia e historial | PostgreSQL aislado; sesión válida | Incidencia válida | POST /incidencias; consultar datos e historial en BD | Se conservan incidencia y registro de historial | — | Pendiente |
| CP-I03 | RF02, RNF03, Regla 6 | Integrar sesión, roles y revocación | Usuarios admin y estándar | Token de estándar | Login; intentar DELETE; logout; reutilizar token; consultar revocados | 403 en DELETE; token revocado y rechazado, fila persistida | — | Pendiente |
| CP-I04 | RF05, RF07, RF09, RF10 | Integrar estados, historial e indicadores | Incidencia creada | Estados permitidos y cambio de título | Cambiar estado a cerrada; editar; reabrir; consultar historial e indicadores | Edición cerrada: 409; reapertura e indicadores coherentes con BD | — | Pendiente |
| CP-I05 | RF06, RF08, RF09, Regla 6 | Verificar FK, filtros y borrado | Admin autenticado; usuarios e incidencias | responsable_id y filtros | Asignar; filtrar; eliminar como admin; consultar tablas | Relación válida, filtros correctos, historial dependiente eliminado en cascada | — | Pendiente |
| CP-I06 | RF03, RF09 | Comprobar rollback transaccional | BD aislada; fallo de historial inducido en prueba | Incidencia válida | Provocar fallo al confirmar historial; verificar BD | 500 y ninguna fila huérfana | — | Pendiente |

## Sistema y funcionales (5)

Precondición común: interfaz integrada, backend y BD saludables; datos ficticios preparados. Si la interfaz no existe aún, marcar Bloqueado y documentar la causa.

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-S01 | RF01, RF02 | Registrar cuenta e iniciar/cerrar sesión | Interfaz; correo no registrado | Nombre, email de prueba, contraseña válida | Completar registro; iniciar sesión; cerrar sesión; intentar volver a vista protegida | Cuenta creada; acceso concedido; tras logout se exige autenticación | — | Pendiente |
| CP-S02 | RF03, RF04 | Registrar y consultar incidencia | Sesión válida; interfaz activa | Título “Fallo de impresora”, descripción, prioridad media | Crear incidencia desde formulario; abrir listado y detalle | Incidencia visible persistida con estado pendiente | — | Pendiente |
| CP-S03 | RF05, RF06 | Actualizar y asignar responsable | Incidencia modificable; usuario registrado | Nuevo título, responsable existente | Editar título y asignar desde interfaz; recargar | Los cambios se muestran y persisten | — | Pendiente |
| CP-S04 | RF07, RF09 | Gestionar estados y consultar historial | Incidencia creada | en_proceso, resuelta, cerrada y reapertura | Cambiar estados desde interfaz y revisar historial | Estado visible actualizado; cambios y reapertura registrados | — | Pendiente |
| CP-S05 | RF08, RF10 | Buscar, filtrar y verificar panel | Datos semilla con conteos conocidos | Texto, prioridad, estado, responsable | Aplicar filtros; comparar lista y panel con datos semilla | Solo registros coincidentes; indicadores coherentes | — | Pendiente |

## Negativas y valores límite (4)

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-N01 | RF03, Regla 1 | Rechazar incidencia sin título | Sesión válida; formulario disponible o API | Título vacío o solo espacios | Intentar enviar creación | No crea registro; error de validación (API 422) | — | Pendiente |
| CP-N02 | RF03, Regla 2 | Rechazar valor fuera de dominio | Sesión válida; API disponible | Prioridad urgente | Enviar POST /incidencias con prioridad inválida | 422; no se almacena incidencia | — | Pendiente |
| CP-N03 | RF05, Regla 3 | Rechazar edición de una cerrada | Sesión válida; incidencia cerrada | Título diferente | Intentar modificar la incidencia cerrada | 409; sin alteración de datos | — | Pendiente |
| CP-N04 | RF04, RF08, RNF02 | Comprobar límite de tamaño de página | Sesión válida; al menos 201 registros de prueba | limite=200 y limite=201 | Consultar listado con ambos límites | limite=200 responde 200 con hasta 200 elementos; limite=201 responde 422 (`less_than_equal`, rango declarado 1–200) | Confirmado el 31/12/2026 contra la API: 200 → 200, 201 → 422 | Aprobado (límite) |

## Software orientado a objetos (5)

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-OO01 | RF07 | Comprobar estados del objeto | Instancia Incidencia | Estados válidos y reapertura | Invocar método de cambio de estado secuencialmente | Transiciones y estados correctos | — | Pendiente |
| CP-OO02 | RF03, RF09 | Verificar interacción gestor-repositorio | Gestor con MagicMock | Incidencia y usuario de prueba | Crear incidencia; inspeccionar llamadas al repositorio | Guarda una vez y registra historial con usuario correcto | — | Pendiente |
| CP-OO03 | RF06, Regla 4 | Verificar interacción al asignar inexistente | Repositorio simulado | Identificador de usuario inexistente | Configurar mock sin usuario; asignar | Lanza excepción, consulta usuario y no guarda | — | Pendiente |
| CP-OO04 | RF04, RF05, RF09 | Manejar excepción y cambios vacíos | Gestor con MagicMock | ID inexistente y actualización sin diferencias | Consultar ID inexistente; ejecutar actualización idéntica | NoEncontradoError; sin escrituras ni historial por actualización sin cambios | — | Pendiente |
| CP-OO05 | RF01, RF02, RNF03 | Comprobar servicio de autenticación | Repositorio simulado | Primer usuario, correo duplicado, token | Registrar; repetir correo; iniciar y cerrar sesión; validar token | Primer rol admin; duplicado rechazado; token válido antes e inválido tras logout | — | Pendiente |

## Plantilla para agregar un caso

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-XXX | RF/RNF/regla | Qué se verifica | Ambiente y datos previos | Valores ficticios | Pasos reproducibles | Comportamiento observable | Fecha, commit, resultado y evidencia | Pendiente |

## Fuente y control

Fuentes: docs/guias/plan-de-trabajo---karina-moreno-solo-v-v.txt; docs/informe/secciones-kevin-3-6-7-10.txt (§3 y §10); docs/informe/anexos/anexo-f-contrato-api.txt; docs/informe/informe-consolidado.txt. El aporte de Kevin reporta aprobación de los casos CP-U, CP-I y CP-OO; se conserva como antecedente, pendiente de enlazar/verificar evidencia propia o consensuada. El límite superior de paginación quedó confirmado el 31/12/2026: `limite=201` responde 422 y `limite=200` responde 200.
