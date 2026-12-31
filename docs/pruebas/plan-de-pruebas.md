# Plan de Pruebas — IncidentFlow (Anexo A)

| Dato | Descripción |
|---|---|
| Proyecto | IncidentFlow — Grupo 6 |
| Asignatura | Verificación y Validación de Software |
| Responsable | Karina Elizabeth Moreno Cadena (líder de QA) |
| Versión | 1.0 — propuesta para revisión del equipo |
| Fecha | 29/12/2026 |
| Base de referencia | Rama develop (documentación consultada el 29/12/2026) |

## 1. Objetivos de las pruebas

**Objetivo general.** Verificar y validar que IncidentFlow cumpla los requerimientos funcionales, las reglas de negocio y los criterios no funcionales definidos, mediante pruebas documentadas, reproducibles y trazables.

**Objetivos específicos.**
- Comprobar el comportamiento de las clases de dominio, servicios y API REST.
- Verificar la persistencia de incidencias, usuarios, historial y operaciones transaccionales en PostgreSQL.
- Validar los escenarios de uso desde la interfaz, incluyendo datos válidos, inválidos y valores límite.
- Medir la capacidad de respuesta del listado de incidencias con JMeter y detectar degradación bajo estrés.
- Gestionar defectos, ejecutar regresiones y conservar evidencia de cada caso.

## 2. Alcance

Incluye el backend FastAPI, las reglas del dominio y los modelos, la persistencia con PostgreSQL 16, el frontend servido por Nginx, autenticación y autorización, integración entre componentes, disponibilidad, rendimiento, automatización y trazabilidad. Se emplean datos ficticios y ambientes aislados, sin modificar información real.

Se excluyen app móvil, notificaciones, sistemas externos y pruebas sobre infraestructura ajena. Un caso sin su precondición se registra como bloqueado, no como aprobado ni fallido.

Actualización del 31/12/2026: la interfaz ya está integrada en `develop` (PR #29 y #31, servida por Nginx con los indicadores corregidos). Los cinco casos de sistema y los cuatro negativos/límite quedan desbloqueados y pendientes de ejecución sobre las vistas reales.

## 3. Funcionalidades que serán evaluadas

Tabla A.1. Requerimientos funcionales y comprobación prevista (las rutas son internas del backend; Nginx antepone /api/ al consumirlas).

| Código | Funcionalidad | Verificación prevista |
|---|---|---|
| RF01 | Registro de usuarios | POST /auth/registro: alta, correo duplicado, datos inválidos. |
| RF02 | Autenticación | Login, logout, sesión válida y rechazo del token revocado. |
| RF03 | Registro de incidencias | Creación válida, estado inicial, título, prioridad y fechas. |
| RF04 | Consulta de incidencias | Listado paginado y detalle; identificador inexistente. |
| RF05 | Actualización de incidencias | Modificación permitida y rechazo cuando está cerrada. |
| RF06 | Asignación de responsables | Asignación entre usuarios registrados y rechazo de inexistentes. |
| RF07 | Gestión de estados | Transiciones y reapertura con historial. |
| RF08 | Búsqueda y filtrado | Prioridad, estado, responsable y texto. |
| RF09 | Historial de cambios | Registro persistente y consulta de las operaciones. |
| RF10 | Panel de indicadores | Totales, prioridades, porcentajes y tiempos de resolución. |

Tabla A.2. Reglas de negocio.

| Regla | Condición de aceptación |
|---|---|
| Regla 1 | No se admite incidencia sin título (422). |
| Regla 2 | Prioridad baja, media, alta o crítica; valores inválidos: 422. |
| Regla 3 | Una incidencia cerrada no puede editarse sin reabrirse (409). |
| Regla 4 | Solo puede asignarse a un usuario registrado (422 si no existe). |
| Regla 5 | La fecha de resolución no es anterior a la de registro (422 si lo es). |
| Regla 6 | Solo el administrador puede eliminar incidencias (403 para rol estándar). |

Tabla A.3. Requerimientos no funcionales.

| Código | Evaluación |
|---|---|
| RNF01 Disponibilidad | GET /health: 200 con status ok y BD operativa; 503 degraded ante fallo de BD; recuperación posterior. |
| RNF02 Rendimiento | Listado RF04 con 20 usuarios concurrentes durante 3 min; percentil 95 inferior a 2 s. |
| RNF03 Seguridad | Hash bcrypt, autenticación, autorización por rol e invalidación tras logout. |
| RNF04 Portabilidad | Arranque del stack mediante Docker Compose y scripts del repositorio. |
| RNF05 Mantenibilidad | Revisión de separación dominio, servicios, repositorio, rutas y configuración. |
| RNF06 Automatización | Ejecución del script test.sh y comprobación de GitHub Actions. |
| RNF07 Trazabilidad | Identificar cada caso, requisito, resultado y evidencia en la matriz. |
| RNF08 Monitoreo | Revisar GET /metrics y logs de solicitudes (método, ruta, código y duración). |

## 4. Tipos y niveles de prueba

Tabla A.4. Distribución inicial de casos.

| Nivel o tipo | Cantidad planificada en la matriz | Técnica y propósito |
|---|---:|---|
| Unitarias | 13 | Aislamiento de reglas y valores límite; parametrización con pytest. |
| Integración | 6 | API y PostgreSQL real; persistencia, integridad y rollback. |
| Sistema / funcionales | 5 | Caja negra y flujos de usuario desde la interfaz. |
| Negativas y valores límite | 4 | Particiones de equivalencia, datos inválidos y límites. |
| Orientadas a objetos | 5 | Estados del objeto, excepciones e interacción con repositorio simulado (MagicMock). |
| **Total matriz inicial** | **33** | Incluye CP-U07c y supera los mínimos del plan individual. |

Las pruebas de API y configuración se verifican con TestClient, incluyendo códigos HTTP del contrato. La suite automatizada puede contener pruebas parametrizadas adicionales; su cantidad no debe confundirse con la cantidad de filas de la matriz. Se agrega una ejecución de carga y tres escalones de estrés (20, 40 y 60 usuarios) en el Anexo E, por separado de los 33 casos iniciales. Se aplican pruebas de regresión después de corregir defectos.

## 5. Herramientas y ambiente

| Herramienta | Utilidad |
|---|---|
| pytest / pytest-cov | Ejecución de pruebas, aserciones y cobertura de líneas. |
| unittest.mock (MagicMock) | Simulación del repositorio e inspección de interacciones entre clases. |
| FastAPI TestClient / Postman | Validación de API y contrato HTTP. |
| PostgreSQL 16 / SQLAlchemy | Integración con motor real, relaciones y transacciones. |
| Navegador / Selenium (opcional) | Validación funcional desde la interfaz y evidencia visual. |
| Apache JMeter 5 | Carga y estrés; promedio, p95, throughput y tasa de error. |
| Docker Compose / GitHub Actions / ruff | Reproducibilidad, automatización, revisión estática y generación de evidencias. |
| Git / GitHub Projects | Control de versiones, PR, tareas Kanban y seguimiento de defectos. |

TEST utiliza SQLite en memoria para la suite independiente; las pruebas de integración utilizan una instancia PostgreSQL de pruebas, nunca la BD de DEV/PROD. Para pruebas manuales y rendimiento se empleará un despliegue aislado y representativo del stack, registrando CPU, RAM, versiones, URL, datos semilla y commit. El listado requiere token válido; usar credenciales ficticias y no publicar secretos. Plan de JMeter: carga de 20 usuarios durante 180 s, luego escalones de estrés 20/40/60, guardando reportes separados; el ramp-up y duración del estrés se documentarán antes de ejecutar.

## 6. Responsables

| Integrante | Responsabilidad |
|---|---|
| Karina Moreno | Elaborar plan, matriz, JMeter, validación funcional, registro de defectos y consolidación de evidencias. |
| Kevin Parra | Aportar casos unitarios, POO, API, cobertura y correcciones de backend. |
| Alexander Villalva | Coordinar integración, infraestructura, Docker, CI/CD y evidencias de despliegue. |
| Andrea Vinueza | Coordinar validación de interfaz, pruebas de sistema y negativas/límite; comunicar bloqueos. |

Todos revisan casos y evidencia, corrigen defectos de su componente y solicitan revisión mediante PR hacia develop.

## 7. Criterios de entrada y salida

**Entrada:** requerimientos y reglas revisados; código actualizado desde develop; contrato API disponible; ambientes y datos de prueba preparados; dependencias instaladas; backend y BD operativos; frontend disponible para casos de sistema; matriz revisada y responsables definidos. La falta de un requisito bloquea solo los casos afectados.

**Salida:** 100 % de los casos planificados ejecutados y aprobados; cobertura de líneas mayor o igual al 80 %; cero defectos críticos abiertos; carga RNF02 con p95 inferior a 2 s; estrés ejecutado y analizado, con punto de degradación documentado si aparece; pipeline satisfactorio y evidencias reproducibles. Los defectos corregidos requieren reejecución y regresión. No se emite aceptación global si hay casos bloqueados, pendientes o fallidos.

## 8. Riesgos identificados y mitigación

| Riesgo | Probabilidad / impacto (estimación) | Mitigación |
|---|---|---|
| Interfaz incompleta | Media / Alta | Materializado y resuelto: se integró el 30/12 (PR #29 y #31); los casos de sistema y negativos/límite quedan por ejecutar sobre las vistas reales. |
| Cambios en rutas, reglas o datos | Media / Alta | Validar contrato y actualizar matriz con revisión del equipo. |
| Configuración incorrecta de BD o contenedores | Media / Alta | Usar los scripts y variables del ambiente correcto; comprobar /health. |
| Datos previos que modifican los resultados | Media / Alta | Sembrar datos ficticios, aislar BD y limpiar entorno de prueba entre corridas. |
| Recursos insuficientes para JMeter | Media / Media | Ejecutar en modo no gráfico, registrar recursos y separar resultados por escenario. |
| Evidencia incompleta o defectos sin trazabilidad | Media / Alta | Registrar ID, commit, fecha, versión, resultado y ruta de evidencia por ejecución. |
| Exposición de credenciales en evidencias | Baja / Alta | Usar secretos locales y ocultar tokens, correos reales y contraseñas. |

## 9. Estrategia de documentación de defectos

Al obtener un resultado diferente al esperado, se crea un registro con ID DEF-001, DEF-002, etc.; caso y requerimiento asociados; descripción; severidad (crítica, alta, media o baja); precondiciones y pasos; resultado esperado y obtenido; evidencia; ambiente y commit; responsable; estado (abierto, en corrección o cerrado/verificado) y acción correctiva. Un defecto se cierra después de comprobar la corrección mediante reejecución y regresión.

La matriz utiliza Pendiente antes de ejecutar y Bloqueado si falta una precondición; tras una ejecución válida, se registra Aprobado o Fallido. El resultado obtenido debe indicar el comportamiento real y enlazar la evidencia. Se conservarán reportes, capturas sin datos sensibles y evidencias en docs/evidencias/ o como artifacts de CI. Los resultados previos de terceros se atribuyen a su ejecución, sin presentarlos como propias pruebas realizadas.

**Entregables:** plan (Anexo A), matriz (Anexo B), registro de defectos (Anexo C), evidencias (Anexo D) y archivos y reportes JMeter (Anexo E).

## Referencias internas

- docs/guias/plan-de-trabajo---karina-moreno-solo-v-v.txt
- docs/informe/informe-consolidado.txt
- docs/informe/secciones-kevin-3-6-7-10.txt (secciones 3, 6, 7 y 10)
- docs/informe/anexos/anexo-f-contrato-api.txt
- backend/README.md
- scripts/test.sh y tests/unit, tests/integration (referidos en la documentación).

Repositorio: https://github.com/alexandervi1/incidentflow/tree/develop
