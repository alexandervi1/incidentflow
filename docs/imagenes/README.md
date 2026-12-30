# Capturas del informe

Imágenes que acompañan al informe y a la defensa. Los diagramas están en
`docs/diagramas/`; aquí van las capturas de pantalla.

El generador inserta una figura en el `.docx` si encuentra un archivo cuyo
nombre empiece por `figura-<sección>-<número>-`, en `docs/imagenes/` o en
`docs/diagramas/`. No hace falta tocar el texto ni el pie: basta dejar el
archivo con ese nombre y regenerar.

## Ya están

| Figura | Archivo | Qué muestra |
|---|---|---|
| 5.1 | `captura-1-kanban-inicial.jpeg` | Tablero Kanban con las columnas y las tarjetas iniciales |
| — | `ui-01-login.png` | Pantalla de acceso y registro, servida por Nginx |
| — | `ui-02-listado.png` | Tablero con KPIs, filtros, estados y responsables |
| — | `ui-03-formulario.png` | Formulario de alta y edición de incidencia |
| — | `cobertura-10-1.png` | Reporte `htmlcov` de las 51 pruebas (99 % redondeado) |

## Pendientes

| Figura | Guardar como | Qué capturar |
|---|---|---|
| 5.2 | `figura-5-2-tablero-cierre.png` | Tablero del equipo con las tarjetas en `HECHO` al cierre |
| 6.1 | `figura-6-1-ambiente-dev.png` | `./scripts/run.sh dev` arriba y `curl -i http://localhost:8000/health` con 200 |
| 6.2 | `figura-6-2-ambiente-test.png` | `./scripts/test.sh` cargando `APP_ENV=test` desde `.env.test.example` |
| 6.3 | `figura-6-3-ambiente-prod.png` | `./scripts/run.sh prod` y `docker compose ps` con `db` y `backend` en `healthy` |
| 7.1 | `figura-7-1-setup.png` | `./scripts/setup.sh` completo, con la versión de Python detectada |
| 7.2 | `figura-7-2-test.png` | `./scripts/test.sh` con `51 passed` y el total de cobertura en `98.53%` |
| 7.3 | `figura-7-3-stop.png` | `./scripts/run.sh stop` y `docker compose ps` sin servicios activos |
| 7.4 | `figura-7-4-pipeline.png` | Pestaña Actions del run en `develop` con los cuatro jobs en verde |
| 7.5 | `figura-7-5-artifacts.png` | Sección *Artifacts* de ese run (`htmlcov`, JUnit y evidencias) |

## Cómo tomarlas

1. Terminal de Windows (PowerShell o Git Bash) a 120–140 columnas, fuente 11–12
   pt, para que el texto se lea al imprimir en A4.
2. Recortar solo la ventana del terminal o del navegador, sin barras del
   sistema ni notificaciones.
3. Guardar como PNG en `docs/imagenes/` con el nombre exacto de la tabla.
4. Regenerar el documento:

```bash
python docs/informe/plantilla/generar_plantilla.py
powershell -NoProfile -ExecutionPolicy Bypass -File docs/informe/plantilla/exportar_pdf.ps1
```

El generador deja de poner la nota «Captura pendiente» en cuanto encuentra el
archivo, y el pie de figura ya existe en el texto de cada sección.

## Ojo con la cobertura

El texto de §10.5 cita 98,53 % con dos decimales; el reporte HTML redondea a
99 %. Si `cobertura-10-1.png` se inserta como figura, el pie debe explicar el
redondeo o el documento parecerá contradecirse.
