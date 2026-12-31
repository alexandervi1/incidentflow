# Evidencias — Docker y Docker Compose (secciones 8 y 11)

Salidas reales de terminal, ejecutadas en el equipo de Alexander (Windows 11,
Git Bash) el 2026-12-28. Los `.txt` son la fuente verificable de las figuras del
informe: se pueden reproducir con los comandos que encabezan cada archivo.

Entorno: Docker 29.9.1 (build dfc520d), Docker Compose v5.6.0, PostgreSQL
16-alpine y backend Python 3.12 en la imagen `incidentflow-backend`.

**Nota de puertos:** en esta máquina el 8000 y el 8080 ya estaban ocupados por
otro proyecto (contenedor `sgo-nginx`), así que el stack se levantó con
`BACKEND_PORT=8001 FRONTEND_PORT=8081`. Los valores documentados siguen siendo
8000/8080; compose los toma de `.env` y se pueden sobreescribir por variable de
entorno sin tocar el código.

| Figura | Archivo | Contenido |
|---|---|---|
| 11.1 | `docker-01-entorno-y-build.txt` | `docker --version`, `docker compose version`, `docker build`, `docker images` |
| 11.2 | `docker-02-config-y-stack.txt` | `docker compose config -q`, servicios, `docker compose up -d --build` |
| 11.3 | `docker-03-health-y-proxy.txt` | `docker compose ps`, `/health`, proxy `/api/health`, raíz del frontend |
| 11.4 | `docker-04-logs-y-fallo.txt` | logs del backend y simulacro de caída/recuperación de la BD |
| 11.5 | `docker-05-down.txt` | `docker compose down`, volumen `incidentflow_pgdata` |
| 8.1 | GitHub Actions | run `52683014933` en `develop`: 4 jobs verdes, 1 m 28 s y 3 artifacts |

## Hallazgos que deben constar en el informe

- La raíz `/` servía la página por defecto de nginx mientras `frontend/` solo
  tenía el `Dockerfile` y `nginx.conf`. Desde la integración de las vistas
  (30/12) sirve la interfaz, y el proxy `/api/` la conecta con el backend. El
  healthcheck propio del frontend sigue pendiente.
- El backend en PROD arranca solo con secretos reales: `docker compose up` se
  ejecutó con un `.env` generado con `DB_PASSWORD` y `SECRET_KEY` aleatorias
  (`.env` está en `.gitignore`).
- La caída se detecta cuando se agota el timeout de conexión: 3,8 s en la corrida
  del 30/12 y 8,9 s en la del 31/12. La recuperación tras volver la BD fue
  automática: `/health` pasó de 503 `degraded` a 200 `ok` en menos de 1 s, sin
  reiniciar el backend.

## Cómo usarlas

Para reproducirlas: abrir una terminal en la raíz del repositorio, pegar los
comandos de cada archivo en el mismo orden (los puertos ocupados exigen las
variables `BACKEND_PORT`/`FRONTEND_PORT`) y comparar la salida.

En el informe, §11.6 cita estos `.txt` desde la Tabla 11.4 y no los inserta como
figura. Las capturas que sí van en el documento son las de ambientes, scripts y
pipeline (figuras 6.1–6.3 y 7.1–7.5), en `docs/imagenes/`.
