# Matriz de casos de prueba y trazabilidad — IncidentFlow (Anexo B)

**Responsable:** Karina Elizabeth Moreno Cadena · **Fecha:** 01/01/2027 · **Versión:** 2.0 (consolidación de ejecución).

33 casos: 13 unitarios, 6 de integración, 5 de sistema, 4 negativos/límite y 5 de POO. La cantidad de filas representa casos documentados, no el número de pruebas parametrizadas que ejecuta pytest. Todos los IDs y resultados esperados de unitarias, integración y POO se basan en la sección 10 del aporte de Kevin; los casos de sistema y negativos son propuestas derivadas de RF y reglas. RNF07 aplica a todas las filas. La columna de resultado obtenido se completa con fecha, commit, ejecución y ruta de evidencia; no se atribuyen como propios los resultados reportados por compañeros.

Estados: Pendiente (sin evidencia de ejecución), Bloqueado (falta precondición), Aprobado o Fallido (según resultado respaldado por evidencia). La ejecución puede ser propia o del equipo; se identifica su procedencia en cada caso. Se emplearon datos ficticios. No se incluyen tokens ni contraseñas en las evidencias.

**EV-CI:** evidencia automatizada del equipo, [GitHub Actions, run 52869054534](https://github.com/alexandervi1/incidentflow/actions/runs/52869054534), sección 10 del informe consolidado y registro de evidencias en Anexo D. Según el informe del equipo, se aprobaron 51 pruebas de la suite unitaria/API/POO y 6 de integración, con cobertura de 98,53 %. Los 24 casos CP-U, CP-I y CP-OO están respaldados por esa ejecución y su trazabilidad en §10; no se atribuyen a una nueva ejecución propia. Fecha de consolidación documental: 01/01/2027, sobre el código y documentación disponibles en `0e04a6c`; la fecha y SHA específicos de la corrida CI corresponden a los metadatos del run enlazado, no necesariamente al commit de consolidación.

**EV-LOCAL:** ejecución propia de Karina Moreno el 01/01/2027 (hora de Ecuador, UTC−5; las marcas del historial pueden corresponder al 02/01/2027 en UTC). Commit de código evaluado: `0e04a6c`, rama `docs/karina-vv-final`. Despliegue local en modo PROD mediante Docker Compose, interfaz y API por `http://localhost:8080`, con datos de prueba. Se adaptó únicamente la sintaxis local de `env_file` por compatibilidad con Compose 2.18.1. Las rutas de las evidencias se indican en cada fila.

## Unitarias (13)

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-U01 | RF03 | Crear incidencia válida | Dominio disponible | Título, descripción, prioridad media | Crear instancia de Incidencia | Incidencia creada, estado pendiente | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U02 | RF03, Regla 1 | Rechazar título inválido | Dominio disponible | Título vacío, espacios y nulo | Invocar validación para cada dato | Se rechaza cada título inválido | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U03 | RF03, Regla 2 | Aceptar prioridades válidas | Dominio disponible | baja, media, alta, critica/crítica y mayúsculas | Validar cada prioridad | Valores aceptados conforme a regla | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U04 | RF03, Regla 2 | Rechazar prioridad inválida | Dominio disponible | urgente, vacío, 1 y nulo | Validar cada prioridad | Se produce error de validación | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U05 | RF05, RF07, Regla 3 | Proteger incidencia cerrada | Incidencia disponible | Estado cerrada; título nuevo | Intentar editar; reabrir y editar | Edición bloqueada hasta reapertura | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U06 | Regla 6, RNF03 | Impedir eliminación por rol estándar | Incidencia y usuario estándar | Rol estandar | Invocar eliminación | Operación denegada, no elimina | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U07 | RF10 | Calcular indicadores | Conjunto controlado de incidencias | Estados, prioridades y tiempos conocidos | Calcular indicadores y comparar con cálculo manual | Totales, porcentaje y promedio correctos | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U07c | RF10 | Excluir no resueltas del promedio de resolución | Conjunto controlado | Incidencias pendientes, resueltas y cerradas | Calcular tiempo promedio | Solo resueltas y cerradas aportan al promedio | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U08 | RF05, Regla 5 | Validar límite de resolución | Fecha de registro fija t | t-1 segundo, t | Validar ambas fechas | Se rechaza anterior; se acepta igualdad | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U09 | RF06, Regla 4 | Rechazar responsable inválido | Incidencia modificable | Usuario nulo o no guardado | Invocar asignación | Error de validación; no asigna | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U10 | RF01, RNF03 | Verificar hash de contraseña | Servicio de autenticación disponible | Contraseña ficticia válida | Generar hash y comprobar con contraseña original | Hash bcrypt distinto del texto; verificación correcta | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U11 | RF03 | Rechazar registro futuro | Reloj conocido | Fecha de registro posterior a ahora | Crear incidencia con fecha futura | Se rechaza la fecha futura | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-U12 | RF05 | Evitar borrado explícito de fecha por PUT | Incidencia con fecha de resolución | fecha_resolucion: null | Enviar PUT de prueba con null | 422; fecha no eliminada | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |

## Integración (6)

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-I01 | RNF01 | Verificar conexión y esquema | PostgreSQL 16 de pruebas arriba | GET /health | Crear esquema de pruebas y consultar health | 200; database ok | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-I02 | RF03, RF09 | Persistir incidencia e historial | PostgreSQL aislado; sesión válida | Incidencia válida | POST /incidencias; consultar datos e historial en BD | Se conservan incidencia y registro de historial | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-I03 | RF02, RNF03, Regla 6 | Integrar sesión, roles y revocación | Usuarios admin y estándar | Token de estándar | Login; intentar DELETE; logout; reutilizar token; consultar revocados | 403 en DELETE; token revocado y rechazado, fila persistida | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-I04 | RF05, RF07, RF09, RF10 | Integrar estados, historial e indicadores | Incidencia creada | Estados permitidos y cambio de título | Cambiar estado a cerrada; editar; reabrir; consultar historial e indicadores | Edición cerrada: 409; reapertura e indicadores coherentes con BD | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-I05 | RF06, RF08, RF09, Regla 6 | Verificar FK, filtros y borrado | Admin autenticado; usuarios e incidencias | responsable_id y filtros | Asignar; filtrar; eliminar como admin; consultar tablas | Relación válida, filtros correctos, historial dependiente eliminado en cascada | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-I06 | RF03, RF09 | Comprobar rollback transaccional | BD aislada; fallo de historial inducido en prueba | Incidencia válida | Provocar fallo al confirmar historial; verificar BD | 500 y ninguna fila huérfana | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |

## Sistema y funcionales (5)

Precondición común: interfaz integrada, backend y BD saludables; datos ficticios preparados. La interfaz quedó integrada (PR #29 y #31); se ejecutaron los cinco casos utilizando la interfaz y, cuando corresponde, la API para consultar historial y filtros.

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-S01 | RF01, RF02 | Registrar cuenta e iniciar/cerrar sesión | Interfaz; correo no registrado | Nombre, email de prueba, contraseña válida | Completar registro; iniciar sesión; cerrar sesión; intentar volver a vista protegida | Cuenta creada; acceso concedido; tras logout se exige autenticación | EV-LOCAL (01/01/2027; `0e04a6c`): Cuenta QA creada (primer usuario admin); sesión iniciada, logout retorna al formulario y al recargar se exige autenticación. Evidencias: [login](../evidencias/CP-S01-login.png), [logout](../evidencias/CP-S01-logout.png). Observación de UI: el mensaje previo «Sesión iniciada» queda visible tras logout hasta recargar. | Aprobado |
| CP-S02 | RF03, RF04 | Registrar y consultar incidencia | Sesión válida; interfaz activa | Título “Fallo de impresora”, descripción, prioridad media | Crear incidencia desde formulario; abrir listado y detalle | Incidencia visible persistida con estado pendiente | EV-LOCAL (01/01/2027; `0e04a6c`): Incidencia ID 1 creada con título Fallo de impresora, prioridad media y estado pendiente; título y descripción visibles en listado. Persistencia observada al continuar la edición y recargar en CP-S03. Evidencia: [CP-S02](../evidencias/CP-S02.png). | Aprobado |
| CP-S03 | RF05, RF06 | Actualizar y asignar responsable | Incidencia modificable; usuario registrado | Nuevo título, responsable existente | Editar título y asignar desde interfaz; recargar | Los cambios se muestran y persisten | EV-LOCAL (01/01/2027; `0e04a6c`): Título actualizado a Fallo de impresora administrativa y responsable Usuario QA Karina asignado; los cambios permanecen visibles tras recarga y sin asignar pasa a 0. Evidencia: [CP-S03](../evidencias/CP-S03.png). | Aprobado |
| CP-S04 | RF07, RF09 | Gestionar estados y consultar historial | Incidencia creada | en_proceso, resuelta, cerrada y reapertura | Cambiar estados desde interfaz y revisar historial | Estado visible actualizado; cambios y reapertura registrados | EV-LOCAL (01/01/2027; `0e04a6c`): Transiciones pendiente → en_proceso → resuelta → cerrada → en_proceso (reapertura) visibles en interfaz; historial consultado mediante GET /api/incidencias/1/historial, con siete registros que incluyen cambios de estado y reapertura. Evidencias: [estados](../evidencias/CP-S04-estados.png), [reapertura](../evidencias/CP-S04-reapertura.png), [historial JSON](../evidencias/CP-S04-historial.json). | Aprobado |
| CP-S05 | RF08, RF10 | Buscar, filtrar y verificar panel | Datos semilla con conteos conocidos | Texto, prioridad, estado, responsable | Aplicar filtros; comparar lista y panel con datos semilla | Solo registros coincidentes; indicadores coherentes | EV-LOCAL (01/01/2027; `0e04a6c`): Con dos incidencias: total 2, resueltas 50 %, sin asignar 1, promedio 0,21 h. Filtros por texto impresora, prioridad media y estado resuelta devuelven únicamente ID 1; filtro por responsable_id=1 verificado también mediante API. Evidencias: [indicadores](../evidencias/CP-S05-indicadores.png), [filtros](../evidencias/CP-S05-filtros.png), [API JSON](../evidencias/CP-S05-filtros.json). | Aprobado |

## Negativas y valores límite (4)

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-N01 | RF03, Regla 1 | Rechazar incidencia sin título | Sesión válida; formulario disponible o API | Título vacío o solo espacios | Intentar enviar creación | No crea registro; error de validación (API 422) | EV-LOCAL (01/01/2027; `0e04a6c`): POST con título vacío rechazado (HTTP 422); mensaje de validación «No se permite registrar una incidencia sin título». Evidencia: [CP-N01](../evidencias/CP-N01.txt). | Aprobado |
| CP-N02 | RF03, Regla 2 | Rechazar valor fuera de dominio | Sesión válida; API disponible | Prioridad urgente | Enviar POST /incidencias con prioridad inválida | 422; no se almacena incidencia | EV-LOCAL (01/01/2027; `0e04a6c`): POST con prioridad urgente y JSON válido rechazado (HTTP 422); mensaje indica las prioridades admitidas. El primer intento (HTTP 400, cuerpo no parseable) se repitió con JSON válido. Evidencia: [CP-N02](../evidencias/CP-N02.txt). | Aprobado |
| CP-N03 | RF05, Regla 3 | Rechazar edición de una cerrada | Sesión válida; incidencia cerrada | Título diferente | Intentar modificar la incidencia cerrada | 409; sin alteración de datos | EV-LOCAL (01/01/2027; `0e04a6c`): Edición del título de incidencia cerrada rechazada (HTTP 409); se conserva el título original y estado cerrada. La interfaz indica que debe reabrirse antes de modificarla. Evidencia: [CP-N03](../evidencias/CP-N03.png). | Aprobado |
| CP-N04 | RF04, RF08, RNF02 | Comprobar límite de tamaño de página | Sesión válida; al menos 201 registros de prueba | limite=200 y limite=201 | Consultar listado con ambos límites | limite=200 responde 200 con hasta 200 elementos; limite=201 responde 422 (`less_than_equal`, rango declarado 1–200) | EV-LOCAL (01/01/2027; `0e04a6c`): Con al menos 201 registros de prueba, `limite=200` devuelve 200 registros y `limite=201` devuelve HTTP 422 con `less_than_equal`. Revalida el hallazgo del equipo del 31/12/2026. Evidencias: [límite 200](../evidencias/CP-N04-limite200.txt), [límite 201](../evidencias/CP-N04-limite201.txt). | Aprobado |

## Software orientado a objetos (5)

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-OO01 | RF07 | Comprobar estados del objeto | Instancia Incidencia | Estados válidos y reapertura | Invocar método de cambio de estado secuencialmente | Transiciones y estados correctos | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-OO02 | RF03, RF09 | Verificar interacción gestor-repositorio | Gestor con MagicMock | Incidencia y usuario de prueba | Crear incidencia; inspeccionar llamadas al repositorio | Guarda una vez y registra historial con usuario correcto | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-OO03 | RF06, Regla 4 | Verificar interacción al asignar inexistente | Repositorio simulado | Identificador de usuario inexistente | Configurar mock sin usuario; asignar | Lanza excepción, consulta usuario y no guarda | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-OO04 | RF04, RF05, RF09 | Manejar excepción y cambios vacíos | Gestor con MagicMock | ID inexistente y actualización sin diferencias | Consultar ID inexistente; ejecutar actualización idéntica | NoEncontradoError; sin escrituras ni historial por actualización sin cambios | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |
| CP-OO05 | RF01, RF02, RNF03 | Comprobar servicio de autenticación | Repositorio simulado | Primer usuario, correo duplicado, token | Registrar; repetir correo; iniciar y cerrar sesión; validar token | Primer rol admin; duplicado rechazado; token válido antes e inválido tras logout | EV-CI: caso informado como aprobado en §10; respaldo del run 52869054534. Consolidado 01/01/2027. | Aprobado (equipo) |

## Plantilla para agregar un caso

| ID | Requerimiento | Objetivo | Precondiciones | Datos de entrada | Procedimiento | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|---|---|---|
| CP-XXX | RF/RNF/regla | Qué se verifica | Ambiente y datos previos | Valores ficticios | Pasos reproducibles | Comportamiento observable | Fecha, commit, resultado y evidencia | Pendiente |

## Fuente y control

Fuentes: docs/guias/plan-de-trabajo---karina-moreno-solo-v-v.txt; docs/informe/secciones-kevin-3-6-7-10.txt (§3 y §10); docs/informe/anexos/anexo-f-contrato-api.txt; docs/informe/informe-consolidado.txt; [Anexo D](../informe/anexos/anexo-d-evidencias.txt); [registro de evidencias](../evidencias/README.md); run 52869054534. Se conserva la comprobación previa del límite superior de paginación del 31/12/2026, revalidada en la ejecución propia.

### Consolidado de resultados

| Nivel | Casos documentados | Aprobados | Fallidos | Pendientes/bloqueados | Procedencia |
|---|---:|---:|---:|---:|---|
| Unitarias | 13 | 13 | 0 | 0 | EV-CI |
| Integración | 6 | 6 | 0 | 0 | EV-CI |
| Sistema y funcionales | 5 | 5 | 0 | 0 | EV-LOCAL |
| Negativas y límite | 4 | 4 | 0 | 0 | EV-LOCAL |
| POO | 5 | 5 | 0 | 0 | EV-CI |
| **Total** | **33** | **33** | **0** | **0** | **24 EV-CI + 9 EV-LOCAL** |

Los 33 casos documentados cuentan con resultados aprobados según la evidencia local y la evidencia automatizada referenciada del equipo. La matriz distingue los casos de la cantidad de pruebas parametrizadas: 51 ejecuciones de pruebas unitarias/API/POO y 6 de integración se reportan en §10. La observación visual de CP-S01 no modifica el resultado de autenticación y se recomienda tratarla como mejora de retroalimentación de la interfaz.

Las pruebas de rendimiento RNF02 se documentan por separado en el [Anexo E](../informe/anexos/anexo-e-jmeter.txt); no se suman como filas adicionales a los 33 casos. Las ejecuciones locales se limitan a los datos y el entorno descritos; no sustituyen las evidencias de CI.
