# IncidentFlow

Proyecto Integrador **IncidentFlow** — **Grupo 6**

Materia: **DevOps + V&V** · Entrega: **domingo 3 de enero de 2027, 23:59**

IncidentFlow es una aplicación web para registrar, consultar y dar seguimiento a
incidentes. El proyecto se construye con un enfoque ágil (Kanban), control de
versiones con Git Flow simplificado sobre ramas protegidas y un entorno
contenizado reproducible.

---

## Estado del proyecto (30/12/2026)

| Área | Estado | Evidencia |
|---|---|---|
| Backend (RF01–RF10, 6 reglas, JWT, historial, indicadores) | **Completo y verificado** | `backend/`, `backend/README.md` |
| Pruebas automatizadas | **51 unitarias/POO/API + 6 de integración**, cobertura 98,53 % | `scripts/test.sh`, `tests/integration` |
| Pipeline CI/CD | **Verde**, 4 jobs y 9 etapas | [run en develop](https://github.com/alexandervi1/incidentflow/actions/runs/52864647337) |
| Despliegue con Docker Compose | **Verificado**, incluida caída y recuperación de la base | `docs/evidencias/docker-04-logs-y-fallo.txt` |
| Frontend | **Operativo**: login/registro, tablero de incidencias con filtros, formulario de alta/edición, cambio de estado, asignación, KPIs y cierre de sesión | `frontend/`, capturas en `docs/imagenes/ui-*.png` |
| Pruebas de sistema y JMeter | **Completas**: 5 casos de sistema y 4 negativos/límite con evidencia, y carga de 20 usuarios con p95 de 163,40 ms (límite 2 000 ms) | `tests/jmeter/`, `docs/evidencias/CP-*` |
| Informe técnico | **14 secciones** y anexos A–G; 30 páginas con cuerpo de 19 | `docs/informe/` |

---

## Stack tecnológico acordado

| Capa | Tecnología | Detalle |
|------|------------|---------|
| Frontend | Nginx (`nginx:alpine`) + HTML/CSS/JS | Puerto host `8080:80`, proxy inverso `/api/*` → `http://backend:8000/` |
| Backend | Python + FastAPI + Uvicorn | Puerto `8000:8000`, `GET /health` (`200 ok` / `503 degraded`), Swagger en `/docs` |
| Base de datos | PostgreSQL 16 (`postgres:16-alpine`) | Puerto interno `5432`, volumen persistente `pgdata` |
| Orquestación | Docker + Docker Compose | Red interna `incidentflow-net` |
| CI/CD | GitHub Actions | Pipeline de 9 etapas en cada PR; despliegue de demostración con `/health` en `develop` |
| Pruebas | pytest + Apache JMeter | 51 unitarias/POO/API + 6 de integración (98,53 %); JMeter pendiente de ejecución |
| Gestión | GitHub Projects (`IncidentFlow Kanban`) + Issues + PR | 5 columnas y etiquetas por área |

---

## Diagrama de arquitectura

```mermaid
flowchart LR
    U["Usuario / Navegador"]
    J["Apache JMeter<br/>(pruebas de carga)"]
    C["Cliente API / Swagger<br/>localhost:8000"]

    subgraph NET["Red Docker interna: incidentflow-net"]
        F["frontend<br/>nginx:alpine<br/>8080:80"]
        B["backend<br/>FastAPI + Uvicorn<br/>8000:8000<br/>/docs · /health"]
        DB[("db<br/>PostgreSQL 16<br/>puerto interno 5432")]
        V[("Volumen persistente<br/>pgdata")]
    end

    U -->|HTTP :8080| F
    J -->|HTTP :8080| F
    C -->|HTTP :8000| B
    F -->|"proxy inverso /api/* → http://backend:8000/"| B
    B -->|TCP 5432| DB
    DB --- V
```

El mismo diagrama está exportado en
`docs/diagramas/figura-4-1-contenedores.png`, con su fuente Mermaid al lado.

---

## Justificación técnica

- **Monolito modular de 2 servicios + base de datos** en lugar de microservicios:
  el alcance del proyecto no justifica la complejidad operativa de múltiples
  servicios independientes. Un frontend estático servido por Nginx, un backend
  FastAPI y PostgreSQL cubren todos los requisitos con menor costo de
  despliegue, depuración y pruebas.
- **FastAPI + Uvicorn**: framework moderno de Python con validación de datos,
  documentación OpenAPI/Swagger automática (`/docs`), alto rendimiento y
  facilidad para escribir pruebas con pytest.
- **PostgreSQL 16**: base de datos relacional robusta, con integridad
  transaccional y persistencia mediante volumen Docker. Para pruebas unitarias
  en entorno `TEST` se permite SQLite en memoria.
- **Nginx**: servidor ligero para archivos estáticos y proxy inverso, que
  unifica el acceso al frontend y a la API bajo el mismo origen (`/api/*`) y
  simplifica la configuración de CORS.
- **Docker Compose**: reproduce el entorno completo con un solo comando y aísla
  los servicios en la red interna `incidentflow-net`.

---

## Estructura del repositorio

```text
incidentflow/
├── backend/                  # API FastAPI: app/ (dominio, servicios, repositorio, rutas)
│   ├── Dockerfile
│   └── README.md             # Contrato de la API
├── frontend/                 # index.html, app.js y styles.css + Nginx con proxy /api/*
│   ├── Dockerfile
│   └── nginx.conf
├── scripts/                  # setup.sh, run.sh (dev | prod | stop), test.sh
├── tools/                    # capturas_terminal.py: figuras de terminal del informe
├── tests/
│   ├── unit/                 # Unitarias, POO y API con pytest
│   ├── integration/          # CP-I01..CP-I06 contra PostgreSQL
│   └── jmeter/               # Plan de carga y resultados (CSV y statistics.json)
├── .github/workflows/ci-cd.yml  # Pipeline de 9 etapas
├── compose.yaml              # db + backend + frontend con healthchecks
├── docs/
│   ├── bitacoras/            # Bitácoras personales de avances por fase
│   ├── evidencias/           # Salidas reales de Docker y del pipeline
│   ├── guias/                # Guía Git/PR/IA, planes y demostración
│   ├── imagenes/             # Figuras del informe (capturas y salidas de terminal)
│   ├── informe/              # Secciones del informe técnico y plantilla .docx
│   ├── pruebas/              # Plan de pruebas y matriz de casos (Anexos A y B)
│   ├── diagramas/            # Diagramas Mermaid y PNG exportados
│   └── minutas_kanban.md     # Minutas de seguimiento Kanban
├── .env.example              # Plantilla de variables de entorno (sin secretos)
├── .gitignore
└── README.md
```

Los informes HTML de JMeter no se versionan: se regeneran desde el `.jmx` y los
CSV, y solo se conservan las métricas resumidas de cada escenario.

---

## Enlaces rápidos

- [Guía de Git, Pull Requests e IA para el equipo](docs/guias/guia-git-pr-e-ia.txt)
- [Guía de demostración para la defensa](docs/guias/demostracion-defensa.txt)
- [Estructura y estado del informe](docs/informe/informe-consolidado.txt)
- [Evidencias de Docker y del pipeline](docs/evidencias/)
- [Bitácoras de avances](docs/bitacoras/)
- [Minutas Kanban](docs/minutas_kanban.md)
- [Tablero IncidentFlow Kanban (GitHub Projects)](https://github.com/alexandervi1/incidentflow/projects)

---

## Equipo y roles

| Integrante | Usuario GitHub | Rol |
|------------|----------------|-----|
| Alexander Rafael Villalva Dumancela | `alexandervi1` | Líder Técnico / Arquitecto DevOps e Integración |
| Kevin Bryan Parra Burbano | `Thedondayo` | Desarrollador Backend / POO / Scripts / Pruebas Unitarias |
| Andrea Monserrath Vinueza Valdiviezo | `Andrea3691` | Desarrolladora Frontend / Facilitadora Kanban / Pruebas de Sistema |
| Karina Elizabeth Moreno Cadena | `karinaemc` | Líder QA / Plan de Pruebas / JMeter / Defectos |

---

## Flujo de ramas (resumen)

- `main`: rama estable y protegida. Solo recibe cambios mediante Pull Request.
- `develop`: rama de integración protegida. **Todo cambio entra por Pull Request**
  desde una rama de trabajo.
- Ramas de trabajo con prefijo: `feat/`, `fix/`, `docs/`, `test/`, `chore/`.
- **Nunca hacer push directo a `main` ni a `develop`**; el ruleset
  `proteccion-ramas` lo impide.
- Flujo típico:

```bash
git checkout develop
git pull origin develop
git checkout -b feat/mi-tarea
# editar y revisar
git status
git add <archivos>
git commit -m "feat(area): descripción breve"
git push -u origin feat/mi-tarea
# abrir Pull Request con base: develop y compare: feat/mi-tarea
```

---

## Ejecución local

Requisitos: Python >= 3.10, Docker y Docker Compose.

```bash
./scripts/setup.sh      # crea .venv e instala backend/requirements-dev.txt
./scripts/run.sh dev    # PostgreSQL 16 de DEV (localhost:5433) + API con recarga
./scripts/test.sh       # ruff + pytest + cobertura (mínimo 80 %)
./scripts/run.sh prod   # stack completo en Docker Compose (db, backend, frontend)
./scripts/run.sh stop   # detiene el stack y la base de DEV

# pruebas de integración contra PostgreSQL (usa la BD de `run.sh dev`)
DATABASE_URL=postgresql://incidentflow_dev:cambiar_en_entorno_local@localhost:5433/incidentflow_dev \
  pytest tests/integration
```

El workflow `.github/workflows/ci-cd.yml` ejecuta ruff, las pruebas unitarias y de
integración, el build de la imagen y `docker compose config` en cada PR, y el
despliegue de demostración con `/health` en cada push a `develop`. Estado de las
últimas ejecuciones:
<https://github.com/alexandervi1/incidentflow/actions>.

Si los puertos 8000 u 8080 están ocupados, Compose los cambia sin editar
archivos: `BACKEND_PORT=8001 FRONTEND_PORT=8081 ./scripts/run.sh prod`.

Servicios con `run.sh prod`:

- Frontend: `http://localhost:8080` (registro, inicio de sesión y tablero)
- Backend / Swagger: `http://localhost:8000/docs`
- Healthcheck: `http://localhost:8000/health`

Los ambientes y sus variables están en `.env.dev.example`, `.env.test.example`
y `.env.prod.example`; el contrato de la API se documenta en
`backend/README.md`.
