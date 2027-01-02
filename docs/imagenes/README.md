# Capturas del informe

Imágenes que acompañan al informe y a la defensa. Los diagramas están en
`docs/diagramas/`; aquí van las capturas de pantalla.

Las capturas de terminal 6.1–6.3 y 7.1–7.3 son del equipo del backend, tomadas en
Codespaces. `tools/capturas_terminal.py` las regenera desde la salida real de los
scripts y sobrescribe los mismos nombres si se reejecuta.

El generador inserta una figura en el `.docx` si encuentra un archivo cuyo
nombre empiece por `figura-<sección>-<número>-`, en `docs/imagenes/` o en
`docs/diagramas/`. No hace falta tocar el texto ni el pie: basta dejar el
archivo con ese nombre y regenerar.

## Ya están

| Figura | Archivo | Qué muestra |
|---|---|---|
| 5.1 | `captura-1-kanban-inicial.jpeg` | Tablero Kanban con las columnas y las tarjetas iniciales |
| 6.1 | `figura-6-1-ambiente-dev.png` | `run.sh dev`, arranque de PostgreSQL de DEV y `curl -i /health` con 200 |
| 6.2 | `figura-6-2-ambiente-test.png` | `test.sh` con `APP_ENV=test`, ruff limpio y las 51 pruebas recogidas |
| 6.3 | `figura-6-3-ambiente-prod.png` | `run.sh prod`, servicios `healthy`, `compose ps` y `/health` en JSON |
| 7.1 | `figura-7-1-setup.png` | `setup.sh` completo, con la versión de Python y de Docker |
| 7.2 | `figura-7-2-test.png` | Las 51 pruebas, la tabla de cobertura y `98.53%` total |
| 7.3 | `figura-7-3-stop.png` | `run.sh stop`, servicios retirados y `compose ps` sin filas |
| 7.4 | `figura-7-4-pipeline.png` | Run 52683014933 en `develop`: cuatro jobs en verde y 1 m 28 s |
| 7.5 | `figura-7-5-artifacts.png` | Los tres artifacts del run: evidencias, integración y pruebas |
| — | `ui-01-login.png` | Pantalla de acceso y registro, servida por Nginx |
| — | `ui-02-listado.png` | Tablero con KPIs, filtros, estados y responsables |
| — | `ui-03-formulario.png` | Formulario de alta y edición de incidencia |
| — | `cobertura-10-1.png` | Reporte `htmlcov` de las 51 pruebas (99 % redondeado) |

## Pendientes

| Figura | Guardar como | Qué capturar |
|---|---|---|
| 5.2 | `figura-5-2-tablero-cierre.png` | Tablero del equipo con las tarjetas en `HECHO` al cierre |

## Cómo se generaron las de terminal

`tools/capturas_terminal.py` toma las transcripciones reales de `setup.sh`,
`test.sh`, `run.sh dev`, `run.sh prod` y `run.sh stop`, y las compone como
figura con la fuente Consolas y el comando en la cabecera. No hay texto
inventado: cada línea sale de la ejecución. Si cambia un script, se vuelve a
ejecutar y se regeneran:

```bash
bash scripts/setup.sh > /tmp/cap_setup.txt 2>&1
bash scripts/test.sh  > /tmp/cap_test.txt  2>&1
python tools/capturas_terminal.py
```

Las figuras 7.4 y 7.5 son capturas del run público 52683014933 en GitHub
Actions, tomadas en tema claro para imprimir.

## Cómo tomarlas manualmente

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
