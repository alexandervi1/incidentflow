# IncidentFlow

Proyecto Integrador **IncidentFlow** — **Grupo 6**

Materia: **DevOps + V&V** · Entrega: **domingo 3 de enero de 2027, 23:59**

IncidentFlow es una aplicación web para registrar, consultar y dar seguimiento a
incidentes. El proyecto se construye con un enfoque ágil (Kanban), control de
versiones con Git Flow simplificado sobre ramas protegidas y un entorno
contenizado reproducible.

---

## Stack tecnológico acordado

| Capa | Tecnología | Detalle |
|------|------------|---------|
| Frontend | Nginx (`nginx:alpine`) + HTML/CSS/JS | Puerto host `8080:80`, proxy inverso `/api/*` → `http://backend:8000/` |
| Backend | Python + FastAPI + Uvicorn | Puerto `8000:8000`, `GET /health` (`200 ok` / `503 degraded`), Swagger en `/docs` |
| Base de datos | PostgreSQL 16 (`postgres:16-alpine`) | Puerto interno `5432`, volumen persistente `pgdata` |
| Orquestación | Docker + Docker Compose | Red interna `incidentflow-net` |
| CI/CD | GitHub Actions | Verificaciones automáticas y pruebas |
| Pruebas | pytest + Apache JMeter | Pruebas unitarias/API y pruebas de rendimiento |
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
├── backend/                  # API FastAPI + Uvicorn (en construcción)
├── frontend/                 # HTML/CSS/JS servido por Nginx (en construcción)
├── scripts/                  # Scripts de apoyo del equipo
├── tests/
│   ├── unit/                 # Pruebas unitarias con pytest
│   └── jmeter/               # Pruebas de rendimiento con Apache JMeter
├── .github/workflows/        # Pipelines de GitHub Actions
├── docs/
│   ├── bitacoras/            # Bitácoras personales de avances por fase
│   ├── guias/                # Guía Git/PR/IA y planes de trabajo
│   ├── diagramas/            # Diagramas del proyecto (Mermaid / Draw.io)
│   └── minutas_kanban.md     # Minutas de seguimiento Kanban
├── .env.example              # Plantilla de variables de entorno (sin secretos)
├── .gitignore
└── README.md
```

---

## Enlaces rápidos

- [Guía de Git, Pull Requests e IA para el equipo](docs/guias/guia-git-pr-e-ia.txt)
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
despliegue de demostración con `/health` en cada push a `develop`.

Servicios con `run.sh prod`:

- Frontend: `http://localhost:8080` (contenido de la interfaz en desarrollo)
- Backend / Swagger: `http://localhost:8000/docs`
- Healthcheck: `http://localhost:8000/health`

Los ambientes y sus variables están en `.env.dev.example`, `.env.test.example`
y `.env.prod.example`; el contrato de la API se documenta en
`backend/README.md`.
