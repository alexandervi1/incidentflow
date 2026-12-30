"""Renderiza las capturas de terminal del informe a PNG.

Lee las transcripciones reales de /tmp (salida de setup.sh, test.sh, run.sh dev,
prod y stop) y las compone como figuras imprimibles: fondo claro, monoespaciada
y un encabezado con el comando ejecutado.

Uso: python tools/capturas_terminal.py
"""

from __future__ import annotations

import pathlib

from PIL import Image, ImageDraw, ImageFont

RAIZ = pathlib.Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "docs" / "imagenes"
TEMPORAL = pathlib.Path(r"C:\Users\WORKST~1\AppData\Local\Temp")

FUENTE = "C:/Windows/Fonts/consola.ttf"
FUENTE_NEGRITA = "C:/Windows/Fonts/consolab.ttf"

TAMANO = 15
INTERLINEA = 21
MARGEN = 22
ANCHO_MIN = 900
ANCHO_MAX = 1180

FONDO = (255, 255, 255)
BORDE = (203, 213, 225)
CABECERA = (241, 245, 249)
TEXTO = (15, 23, 42)
MANDATO = (30, 64, 175)
GRIS = (100, 116, 139)


def leer(ruta: str) -> list[str]:
    archivo = TEMPORAL / pathlib.Path(ruta).name
    return archivo.read_text(encoding="utf-8").splitlines()


def recortar(lineas: list[str], desde: str, hasta: str | None = None) -> list[str]:
    inicio = next(i for i, linea in enumerate(lineas) if desde in linea)
    fin = len(lineas)
    if hasta:
        fin = next(
            (i + 1 for i, linea in enumerate(lineas[inicio:], inicio) if hasta in linea),
            len(lineas),
        )
    return lineas[inicio:fin]


def envolver(texto: str, ancho: int) -> list[str]:
    if len(texto) <= ancho:
        return [texto]
    partes, actual = [], ""
    for palabra in texto.split(" "):
        if len(actual) + len(palabra) + 1 > ancho:
            partes.append(actual)
            actual = palabra
        else:
            actual = f"{actual} {palabra}".strip()
    partes.append(actual)
    return [p for p in partes if p]


def panel(comando: str, cuerpo: list[str], ancho_caracteres: int) -> Image.Image:
    cuerpo = [linea.replace("\t", "    ").rstrip() for linea in cuerpo]
    mayor = max([len(comando) + 2] + [len(linea) for linea in cuerpo])

    # Baja el cuerpo de letra hasta que la línea más larga entre sin partirse:
    # así las tablas de `docker compose ps` conservan las columnas alineadas.
    tamano = TAMANO
    while tamano > 10 and mayor * tamano * 0.549 > ANCHO_MAX - 2 * MARGEN - 8:
        tamano -= 1
    interlinea = int(tamano * 1.4)
    normal = ImageFont.truetype(FUENTE, tamano)
    negrita = ImageFont.truetype(FUENTE_NEGRITA, tamano)

    lineas: list[tuple[str, tuple[int, int, int]]] = [("$ " + comando, MANDATO)]
    for linea in cuerpo:
        if not linea:
            lineas.append(("", TEXTO))
            continue
        for trozo in envolver(linea, ancho_caracteres):
            lineas.append((trozo, TEXTO))

    ancho_texto = max(len(t) for t, _ in lineas) * tamano * 0.549 + 2 * MARGEN + 8
    ancho = int(max(ANCHO_MIN, min(ANCHO_MAX, ancho_texto)))
    alto_cabecera = interlinea + 14
    alto = alto_cabecera + interlinea * len(lineas) + 2 * MARGEN

    imagen = Image.new("RGB", (ancho, alto), FONDO)
    dibujo = ImageDraw.Draw(imagen)
    dibujo.rectangle([0, 0, ancho - 1, alto - 1], outline=BORDE, width=1)
    dibujo.rectangle([1, 1, ancho - 2, alto_cabecera], fill=CABECERA)
    dibujo.line([0, alto_cabecera, ancho, alto_cabecera], fill=BORDE)

    x = MARGEN
    y = 8
    for i, (texto, color) in enumerate(lineas):
        fuente = negrita if i == 0 else normal
        dibujo.text((x, y), texto, font=fuente, fill=color)
        y += interlinea
    return imagen


def guardar(imagen: Image.Image, nombre: str) -> None:
    ruta = DESTINO / nombre
    imagen.save(ruta, "PNG", optimize=True)
    print(f"{ruta.relative_to(RAIZ)}  {imagen.width}x{imagen.height}  {ruta.stat().st_size // 1024} KB")


def main() -> None:
    desarrollo = leer("/tmp/cap_dev.txt")
    produccion = leer("/tmp/cap_prod.txt")
    parada = leer("/tmp/cap_stop.txt") + ["", "$ docker compose ps"] + leer("/tmp/ps_stop.txt")

    dev_inicio = recortar(desarrollo, "[run] Creando BD de DEV", "Application startup complete.")
    dev_salud = ["", "$ curl -i http://localhost:8000/health"]
    dev_salud += recortar(desarrollo, "HTTP/1.1 200 OK")

    def buscar(lineas: list[str], fragmento: str) -> str:
        return next((l for l in lineas if fragmento in l), fragmento)

    prod_inicio = [
        buscar(produccion, "[run] Validando compose.yaml"),
        buscar(produccion, "[run] Construyendo y levantando servicios"),
        " " + buscar(produccion, "Container incidentflow-db Healthy").strip(),
        " " + buscar(produccion, "Container incidentflow-backend Healthy").strip(),
        " " + buscar(produccion, "Container incidentflow-frontend Started").strip(),
        buscar(produccion, "[run] API disponible"),
        "",
        "$ docker compose ps --format 'table {{.Name}}\\t{{.Status}}'",
    ]
    prod_ps = leer("/tmp/ps_fmt.txt")
    prod_salud = ["", "$ curl -s http://localhost:8000/health"] + leer("/tmp/health_prod.txt")

    pruebas = leer("/tmp/cap_test.txt")
    test_ambiente = recortar(pruebas, "[test] Ambiente:", "collected 51 items")
    test_resumen = recortar(pruebas, "collected 51 items", "tests\\unit\\test_reglas_negocio.py")
    test_resumen += [""]
    test_resumen += recortar(pruebas, "Name ", "Required test coverage")
    test_resumen += recortar(pruebas, "51 passed")

    guardar(panel("./scripts/setup.sh", leer("/tmp/cap_setup.txt"), 96), "figura-7-1-setup.png")
    guardar(panel("./scripts/run.sh dev", dev_inicio + dev_salud, 96), "figura-6-1-ambiente-dev.png")
    guardar(panel("./scripts/test.sh", test_ambiente, 96), "figura-6-2-ambiente-test.png")
    guardar(panel("./scripts/run.sh prod", prod_inicio + prod_ps + prod_salud, 108), "figura-6-3-ambiente-prod.png")
    guardar(panel("./scripts/run.sh stop", parada, 96), "figura-7-3-stop.png")
    guardar(panel("./scripts/test.sh", test_resumen, 96), "figura-7-2-test.png")


if __name__ == "__main__":
    main()
