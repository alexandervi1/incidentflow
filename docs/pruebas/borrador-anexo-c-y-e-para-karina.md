# Borrador para Karina — campos que exige la docente en Anexo C y Anexo E

**Estado:** BORRADOR de Alexander, sin aplicar al informe. La Actividad 8 de las
instrucciones pide por defecto: identificador, descripción, severidad, pasos
para reproducir, resultado esperado, resultado obtenido, estado y acción
correctiva. La Actividad 6 pide justificar si la carga de 20 usuarios × 3 min es
representativa e identificar el punto de degradación del servicio.

Nada de esto se incorpora al Anexo C ni al Anexo E hasta que Karina lo revise,
corrija lo que no corresponda y lo apruebe. Lo que está entre [corchetes] es lo
que tengo que confirmar con ella.

## 1. Anexo C — Tabla C.1 con los ocho campos

Propuesta de Tabla C.1 ampliada. Las columnas nuevas son **Pasos**, **Esperado**,
**Obtenido** y **Estado**; se conservan Descripción, Severidad, Corrección y
Commit. El texto de las columnas nuevas sale de la descripción de cada defecto
que ya está en el Anexo C y de los casos de la matriz; no hay datos nuevos.

| DEF | Descripción | Severidad | Pasos para reproducir | Resultado esperado | Resultado obtenido | Estado | Acción correctiva | Commit |
|---|---|---|---|---|---|---|---|---|
| DEF-001 | El ambiente PROD permitía iniciar con secretos de ejemplo o una configuración de base de datos no válida. | Crítica | 1) Configurar PROD con `SECRET_KEY` o `DB_PASSWORD` de ejemplo, o sin PostgreSQL; 2) iniciar el backend; 3) observar el arranque. | El backend no inicia con valores de ejemplo ni sin PostgreSQL. | El arranque se completaba con configuración de ejemplo. | Corregido; verificado por las pruebas de configuración estricta de PROD (§10.3). | Se impide el inicio sin `SECRET_KEY` propia, con `DB_PASSWORD` de ejemplo o sin PostgreSQL; se generan claves aleatorias para PROD. | 0add5d8, 5a4fbcf |
| DEF-002 | La creación de incidencias aceptaba una fecha de registro futura. | Alta | 1) Con sesión válida, `POST /incidencias` con `fecha_registro` posterior a la hora actual; 2) observar la respuesta. | 422; la incidencia no se crea. | La incidencia se creaba con la fecha futura. | Corregido; verificado con CP-U11. | Se valida `fecha_registro` y se rechaza una fecha futura que supere la tolerancia de cinco minutos. | 0add5d8 |
| DEF-003 | La actualización mediante PUT con `fecha_resolucion: null` era ignorada, dejando una semántica ambigua respecto de la resolución. | Media | 1) Crear una incidencia; 2) `PUT /incidencias/{id}` con `fecha_resolucion: null`; 3) consultar la incidencia. | 422; la fecha no se modifica por PUT. | El valor nulo se ignoraba y la semántica quedaba ambigua. | Corregido; verificado con CP-U12. | Se rechaza explícitamente el valor nulo con HTTP 422; la fecha se limpia mediante un cambio de estado. | 0add5d8 |
| DEF-004 | El promedio de tiempo de resolución consideraba incidencias que aún no se encontraban resueltas. | Media | 1) Crear incidencias pendientes, resueltas y cerradas con tiempos conocidos; 2) consultar los indicadores; 3) comparar con el cálculo manual. | El promedio solo cuenta resueltas y cerradas. | El promedio incluía incidencias no resueltas. | Corregido; verificado con CP-U07c. | Se ajusta el cálculo para considerar exclusivamente incidencias resueltas o cerradas. | 5a4fbcf |
| DEF-005 | La incidencia y su historial podían escribirse sin atomicidad, con riesgo de persistencia parcial ante un error. | Alta | 1) Provocar un fallo al escribir el historial (repositorio simulado); 2) intentar guardar la incidencia; 3) consultar las tablas. | Reversión completa; ninguna fila huérfana. | Riesgo de persistencia parcial de la incidencia sin su historial. | Corregido; verificado con CP-I06. | `flush` y transacción por solicitud con confirmación antes de responder; ante fallo se revierte la operación completa. | 0add5d8, 5a4fbcf |
| DEF-006 | El frontend servía la página predeterminada de Nginx en lugar de la aplicación IncidentFlow. | Alta | 1) `docker compose up -d`; 2) abrir `http://localhost:8080/`. | Se muestra la interfaz de IncidentFlow. | Se mostraba la página predeterminada de Nginx. | Corregido; verificado con CP-S01 a CP-S05 y las capturas `ui-01` a `ui-03`. | Se integran las vistas de autenticación e incidencias, lógica y estilos (PR #29); el Dockerfile publica solo los archivos de la aplicación (PR #31). | a18c704, 29d05ba |

A confirmar con Karina:

1. Los pasos de DEF-001 y DEF-003: ¿se reproducen como los escribí o los
   ajustamos a lo que pasó en la práctica?
2. El «resultado obtenido» de DEF-001 y DEF-002 lo redacté como «se completaba
   con la configuración de ejemplo» / «la incidencia se creaba»; ¿correcto?
3. ¿El Estado «Corregido; verificado por …» es el que quiere, o prefiere
   separar una columna de verificación (caso de la matriz) del estado?

## 2. Anexo E — representatividad y punto de degradación

Insertar al final de **E.6 Conclusión y limitaciones** (no ocupa páginas del
cuerpo; va en anexo):

> **Representatividad.** La carga de 20 usuarios concurrentes coincide con la
> carga de referencia del enunciado. Cada hilo consulta el listado cada
> 1 000 ms, con el tiempo de respuesta sumado a esa pausa: con 20 usuarios el
> throughput medido fue de 19,02 solicitudes/s, es decir, aproximadamente una
> consulta por segundo y por usuario. Ese patrón es representativo de
> [confirmar con Karina: p. ej. «un equipo de soporte de 20 agentes que
> consultan el listado de incidencias a la vez»]; no representa a otros
> patrones (escrituras, filtros combinados, listados sin paginar). El patrón
> de solicitudes y la paginación (`limite=50`) están fijados en el plan.

> **Punto de degradación.** No se alcanzó dentro del rango evaluado. Hasta
> 60 usuarios el p95 permaneció por debajo del umbral (máximo 371,35 ms a
> 40 usuarios) y no se registraron errores; el mayor tiempo máximo se observó
> con 60 usuarios (775 ms). La capacidad máxima del sistema no se midió
> (§E.6).

A confirmar con Karina:

4. La justificación de representatividad: ¿qué argumento del contexto de
   TechSolutions usa (tamaño del equipo de soporte, patrón de consulta) y
   quiere citarlo? La frase entre [corchetes] es el hueco a llenar.
5. ¿Le parece bien redactar el punto de degradación como «no alcanzado hasta
   60 usuarios», con los datos de la Tabla E.3, o quiere una frase sobre el
   máximo observado (775 ms a 60) como señal de acercamiento al límite?

## 3. Otras dos decisiones que le corresponden

6. **Compatibilidad y usabilidad (CP-S06, CP-S07 ya añadidos a la matriz,
   versión 2.1):** confirmar el texto de ambos casos y, si recuerda el
   navegador y versión de su estación el 01/01, anotarlos en CP-S07. Si no hay
   registro, se queda como está («no se registró navegador ni versión»).
7. **Hallazgo de usabilidad del mensaje «Sesión iniciada» tras cerrar sesión:**
   ¿se queda como observación en CP-S06/§12.2, como está, o quiere registrarlo
   como DEF-007 en el Anexo C? Con DEF-007 el anexo pasa a siete defectos y
   habría que ajustar la frase «seis defectos» de §12.1.

## 4. Cambios ya aplicados por Alexander en el PR

- Matriz: la fila de ejemplo `CP-XXX` ya no dice «Pendiente» (dice «fila de
  ejemplo, no cuenta en el consolidado»); versión 2.1 con CP-S06 y CP-S07;
  consolidado 35 casos (13 U, 6 I, 7 S, 4 N, 5 OO; 24 EV-CI + 11 EV-LOCAL).
- §9.2: 35 casos y once de sistema y negativos.
- §12.2: frase de compatibilidad con el alcance de CP-S07.
- §4.6: eliminado el punto que decía que el frontend aún no tenía interfaz.
- Anexo D: D-21 menciona CP-S06 y CP-S07 y las capturas `ui-01` a `ui-03`.
- Anexo A (`plan-de-pruebas.md`) no se tocó: «Total matriz inicial 33» es el
  plan fechado; si quiere, se le añade una nota de actualización a 35.
