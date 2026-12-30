"""Arma el informe IncidentFlow a partir de las secciones y los anexos del repositorio.

Uso:
    pip install python-docx
    python docs/informe/plantilla/generar_plantilla.py

Entrada: docs/informe/secciones-*.txt (texto de cada responsable) y los anexos
de docs/informe/anexos/.
Salida: docs/informe/plantilla-informe.docx
El documento generado se versiona; este script existe para reconstruirlo cuando
cambie el texto de una sección, un diagrama o el formato.
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RAIZ = Path(__file__).resolve().parents[3]
INFORME = RAIZ / "docs" / "informe"
SALIDA = INFORME / "plantilla-informe.docx"

AZUL = RGBColor(0x1F, 0x38, 0x64)
GRIS = RGBColor(0x80, 0x80, 0x80)

FUENTES = {
    3: "secciones-kevin-3-6-7-10.txt",
    4: "secciones-alexander-4-8-11.txt",
    6: "secciones-kevin-3-6-7-10.txt",
    7: "secciones-kevin-3-6-7-10.txt",
    8: "secciones-alexander-4-8-11.txt",
    10: "secciones-kevin-3-6-7-10.txt",
    11: "secciones-alexander-4-8-11.txt",
    1: "secciones-andrea-1-2-5-13-14.txt",
    2: "secciones-andrea-1-2-5-13-14.txt",
    5: "secciones-andrea-1-2-5-13-14.txt",
    13: "secciones-andrea-1-2-5-13-14.txt",
    14: "secciones-andrea-1-2-5-13-14.txt",
}

SECCIONES = [
    (1, "Introducción"),
    (2, "Descripción del problema"),
    (3, "Requerimientos"),
    (4, "Arquitectura"),
    (5, "Metodología de desarrollo"),
    (6, "Infraestructura y ambientes"),
    (7, "Automatización"),
    (8, "Integración y entrega continua (CI/CD)"),
    (9, "Estrategia de verificación y validación"),
    (10, "Resultados de pruebas"),
    (11, "Verificación del despliegue"),
    (12, "Problemas encontrados"),
    (13, "Conclusiones"),
    (14, "Recomendaciones"),
]

ANEXOS = [
    ("Anexo A. Plan de pruebas", None, "Pendiente: Karina — docs/pruebas/plan-de-pruebas"),
    ("Anexo B. Matriz de trazabilidad de casos", None, "Pendiente: Karina — 25+ casos con 9 campos"),
    ("Anexo C. Registro de defectos", None, "Pendiente: Karina — DEF-001 en adelante"),
    ("Anexo D. Evidencias", "docs/informe/anexos/anexo-d-evidencias.txt", None),
    ("Anexo E. Resultados de JMeter", None, "Pendiente: Karina — .jmx y gráficos"),
    ("Anexo F. Contrato de la API", "docs/informe/anexos/anexo-f-contrato-api.txt", None),
    (
        "Anexo G. Guía de despliegue reproducible",
        "docs/informe/anexos/anexo-g-despliegue.txt",
        None,
    ),
]

SUBSECCIONES_PENDIENTES = {
    9: [
        "9.1 Objetivo y alcance de la V&V",
        "9.2 Niveles de prueba",
        "9.3 Técnicas aplicadas",
        "9.4 Herramientas",
        "9.5 Criterios de entrada y salida",
    ],
    12: [
        "12.1 Registro de defectos",
        "12.2 Riesgos y limitaciones conocidas",
        "12.3 Lecciones aprendidas",
    ],
}

INTEGRANTES = [
    ("Alexander Rafael Villalva Dumancela", "DevOps y V&V · líder técnico"),
    ("Kevin Bryan Parra Burbano", "Backend, POO y scripts"),
    ("Andrea Monserrath Vinueza Valdiviezo", "Frontend y facilitación Kanban"),
    ("Karina Elizabeth Moreno Cadena", "QA y V&V"),
]

RESUMEN = (
    "IncidentFlow es una aplicación web para gestionar incidencias en organizaciones "
    "pequeñas: registra cada incidencia con prioridad, la asigna a un responsable, sigue "
    "sus estados con historial completo y calcula indicadores de gestión. El sistema está "
    "construido con FastAPI y PostgreSQL 16, servido por Nginx y orquestado con Docker "
    "Compose; incluye diez requerimientos funcionales, seis reglas de negocio validadas "
    "en el dominio, autenticación con JWT y cierre de sesión invalidable, y tres ambientes "
    "separados (DEV, TEST y PROD)."
)
RESUMEN_2 = (
    "La verificación automatizada suma 51 pruebas unitarias, de programación orientada a "
    "objetos y de API, con 98,53 % de cobertura de líneas sobre una meta de 80 %, más 6 "
    "pruebas de integración contra PostgreSQL 16. El pipeline de GitHub Actions ejecuta las "
    "nueve etapas exigidas en cada Pull Request y despliega el stack de demostración en cada "
    "push a develop, verificando el endpoint /health. La verificación del despliegue incluye "
    "una prueba de fallo y recuperación: al detener la base de datos la API responde 503 y "
    "vuelve a 200 dos segundos después de reiniciarla, sin reiniciar el backend."
)
RESUMEN_3 = (
    "El proyecto se desarrolló en diecisiete días con Kanban, límites de trabajo en progreso "
    "y Pull Requests obligatorios. Estado al cierre: backend y despliegue completos y "
    "verificados; la interfaz web queda en su fase inicial, y por eso las pruebas de sistema, "
    "las pruebas negativas sobre interfaz y la carga con JMeter se declaran como trabajo "
    "pendiente en las secciones 10 y 13."
)
PALABRAS_CLAVE = (
    "Palabras clave: gestión de incidencias, FastAPI, PostgreSQL, Docker Compose, "
    "integración continua, verificación y validación."
)


def configurar_estilos(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(11)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 1.0
    normal.paragraph_format.space_after = Pt(2)

    h1 = doc.styles["Heading 1"]
    h1.font.name = "Arial"
    h1.font.size = Pt(14)
    h1.font.bold = True
    h1.font.color.rgb = AZUL
    h1.paragraph_format.space_before = Pt(10)
    h1.paragraph_format.space_after = Pt(4)
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    h2.font.name = "Arial"
    h2.font.size = Pt(12)
    h2.font.bold = True
    h2.font.color.rgb = AZUL
    h2.paragraph_format.space_before = Pt(6)
    h2.paragraph_format.space_after = Pt(2)
    h2.paragraph_format.keep_with_next = True

    preliminar = doc.styles.add_style("Título de preliminar", 1)
    preliminar.font.name = "Arial"
    preliminar.font.size = Pt(14)
    preliminar.font.bold = True
    preliminar.font.color.rgb = AZUL
    preliminar.paragraph_format.space_before = Pt(0)
    preliminar.paragraph_format.space_after = Pt(10)
    preliminar.paragraph_format.keep_with_next = True

    nota = doc.styles.add_style("Nota de armado", 1)
    nota.font.name = "Arial"
    nota.font.size = Pt(8.5)
    nota.font.italic = True
    nota.font.color.rgb = GRIS
    nota.paragraph_format.space_after = Pt(8)

    pie = doc.styles.add_style("Pie de figura", 1)
    pie.font.name = "Arial"
    pie.font.size = Pt(9)
    pie.font.italic = True
    pie.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pie.paragraph_format.space_after = Pt(4)

    titulo_tabla = doc.styles.add_style("Título de tabla", 1)
    titulo_tabla.font.name = "Arial"
    titulo_tabla.font.size = Pt(9)
    titulo_tabla.font.bold = True
    titulo_tabla.paragraph_format.space_before = Pt(4)
    titulo_tabla.paragraph_format.space_after = Pt(2)
    titulo_tabla.paragraph_format.keep_with_next = True

    for nombre in ("List Bullet", "List Number"):
        try:
            lista = doc.styles[nombre]
        except KeyError:
            continue
        lista.font.name = "Arial"
        lista.font.size = Pt(11)
        lista.paragraph_format.space_after = Pt(1)


def preparar_seccion(seccion, numeracion: str | None, inicio: int | None) -> None:
    seccion.page_width = Cm(21)
    seccion.page_height = Cm(29.7)
    seccion.left_margin = Cm(2.5)
    seccion.right_margin = Cm(2.5)
    seccion.top_margin = Cm(2.5)
    seccion.bottom_margin = Cm(2.5)
    seccion.footer_distance = Cm(1.25)
    aplicar_numeracion(seccion, numeracion, inicio)


def aplicar_numeracion(seccion, numeracion: str | None, inicio: int | None) -> None:
    sect_pr = seccion._sectPr
    existente = sect_pr.find(qn("w:pgNumType"))
    if existente is not None:
        sect_pr.remove(existente)
    if numeracion:
        pg = OxmlElement("w:pgNumType")
        pg.set(qn("w:fmt"), numeracion)
        if inicio is not None:
            pg.set(qn("w:start"), str(inicio))
        columnas = sect_pr.find(qn("w:cols"))
        if columnas is not None:
            columnas.addprevious(pg)
        else:
            sect_pr.append(pg)


def agregar_campo(parrafo, instruccion: str, texto: str = "1") -> None:
    campo = OxmlElement("w:fldSimple")
    campo.set(qn("w:instr"), instruccion)
    run = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = texto
    run.append(t)
    campo.append(run)
    parrafo._p.append(campo)


def configurar_pie(doc: Document, seccion, con_total: bool = True) -> None:
    seccion.footer.is_linked_to_previous = False
    p = seccion.footer.paragraphs[0]
    p.style = doc.styles["Normal"]
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.text = "IncidentFlow · Grupo 6\t"
    # Sin el estilo Footer (que trae tabuladores central y derecho) el único
    # tabulador es el del margen derecho.
    p.paragraph_format.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT)
    p.add_run("Página ")
    agregar_campo(p, " PAGE ")
    if con_total:
        p.add_run(" de ")
        agregar_campo(p, " NUMPAGES ")


def portada(doc: Document) -> None:
    for _ in range(4):
        doc.add_paragraph()

    titulo = doc.add_paragraph()
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = titulo.add_run("IncidentFlow")
    run.font.name = "Arial"
    run.font.size = Pt(30)
    run.font.bold = True
    run.font.color.rgb = AZUL

    subtitulo = doc.add_paragraph()
    subtitulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitulo.add_run("Sistema web de gestión de incidencias con enfoque DevOps y V&V")
    run.font.size = Pt(14)
    run.font.italic = True

    separador = doc.add_paragraph()
    separador.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = separador.add_run("_" * 58)
    run.font.color.rgb = GRIS

    for texto, tamano, negrita in (
        ("Proyecto Integrador", 12, False),
        ("Grupo 6", 13, True),
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(texto)
        run.font.size = Pt(tamano)
        run.font.bold = negrita

    doc.add_paragraph()
    for nombre, rol in INTEGRANTES:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(nombre)
        run.font.size = Pt(11)
        run.font.bold = True
        run = p.add_run(f" — {rol}")
        run.font.size = Pt(10)
        run.font.italic = True

    doc.add_paragraph()
    for texto in (
        "Asignaturas: DevOps · Verificación y Validación de Software",
        "Docente: Ing. Natalia Patricia Layedra Larrea",
        "Escuela Superior Politécnica de Chimborazo (ESPOCH)",
        "Facultad de Informática y Electrónica · Software",
        "Entrega: domingo 3 de enero de 2027",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        p.add_run(texto).font.size = Pt(10)


def resumen_e_indice(doc: Document) -> None:
    doc.add_paragraph("Resumen ejecutivo", style="Título de preliminar")
    for bloque in (RESUMEN, RESUMEN_2, RESUMEN_3):
        doc.add_paragraph(bloque)
    p = doc.add_paragraph()
    run = p.add_run(PALABRAS_CLAVE)
    run.font.italic = True
    run.font.size = Pt(10)

    doc.add_page_break()
    doc.add_paragraph("Índice", style="Título de preliminar")
    indice = doc.add_paragraph()
    agregar_campo(
        indice,
        r'TOC \o "1-1" \h \z \u',
        "Índice automático: en Word, clic derecho > Actualizar campo (o Ctrl+A y F9).",
    )
    nota = doc.add_paragraph(
        "El índice se llena con los títulos de nivel 1 del documento. Se actualiza al exportar "
        "con plantilla/exportar_pdf.ps1 o, en Word, con Ctrl+A y F9.",
        style="Nota de armado",
    )
    nota.paragraph_format.space_before = Pt(6)


REGLETA = re.compile(r"^[=-]{10,}$")
# Solo los títulos de sección van en mayúsculas: "4. ARQUITECTURA" sí, "1. El
# navegador..." de una lista numerada no.
SECCION = re.compile(r"^(\d+)\.\s+[A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ0-9\s,()/&+:—–.-]+$")
SUBTITULO = re.compile(r"^(?:([A-Z])\.(\d+)|(\d+)\.(\d+))\s+(\S.*)$")
BULLET = re.compile(r"^-\s+")
NUMERADA = re.compile(r"^\d+\.\s+")
FIGURA = re.compile(r"^Figura\s+(\d+)\.(\d+)\.\s*(.*)$")
PIE_TABLA = re.compile(r"^Tabla\s+[A-Z0-9]+\.\d+\.")
TOKENS = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`)")
RUTA_IMAGEN = re.compile(r"([\w./-]+\.(?:png|jpe?g))")
CORTE_PIE = re.compile(
    r"\s+(?:Archivo:|Evidencia:|\(Pendiente:|\(Diagrama Mermaid|\(fuente Mermaid)"
)


def aplicar_inline(parrafo, texto: str, tamano: float | None = None, negrita: bool = False) -> None:
    for trozo in TOKENS.split(texto):
        if not trozo:
            continue
        if trozo.startswith("**") and trozo.endswith("**"):
            run = parrafo.add_run(trozo[2:-2])
            run.bold = True
        elif trozo.startswith("`") and trozo.endswith("`"):
            run = parrafo.add_run(trozo[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt((tamano or 11) - 1.5)
            continue
        else:
            run = parrafo.add_run(trozo)
        if negrita:
            run.bold = True
        if tamano:
            run.font.size = Pt(tamano)


def parrafo(doc: Document, texto: str, estilo: str = "Normal", tamano: float | None = None):
    p = doc.add_paragraph(style=estilo)
    aplicar_inline(p, texto, tamano)
    return p


def celdas(linea: str) -> list[str]:
    """Parte una fila de tabla por | sin cortar los que están dentro de `código`.

    Kevin escribe `./scripts/run.sh dev|prod|stop` en una celda; sin este
    control, esos dos pipes se cuentan como columnas nuevas y la tabla queda
    desalineada.
    """
    texto = linea.strip()
    if texto.startswith("|"):
        texto = texto[1:]
    if texto.endswith("|"):
        texto = texto[:-1]
    partes: list[str] = []
    actual: list[str] = []
    en_codigo = False
    for caracter in texto:
        if caracter == "`":
            en_codigo = not en_codigo
            actual.append(caracter)
        elif caracter == "|" and not en_codigo:
            partes.append("".join(actual).strip())
            actual = []
        else:
            actual.append(caracter)
    partes.append("".join(actual).strip())
    return partes


def es_separador(fila: list[str]) -> bool:
    return bool(fila) and all(re.fullmatch(r":?-{2,}:?", c) for c in fila)


ANCHO_TEXTO_CM = 16.0


def agregar_tabla(doc: Document, cabecera: list[str], filas: list[list[str]]) -> None:
    columnas = max([len(cabecera)] + [len(f) for f in filas]) if filas else len(cabecera)
    tabla = doc.add_table(rows=1 + len(filas), cols=columnas)
    tabla.style = "Table Grid"
    tabla.autofit = False
    for i, fila in enumerate([cabecera] + filas):
        for j in range(columnas):
            p = tabla.cell(i, j).paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            aplicar_inline(p, fila[j] if j < len(fila) else "", tamano=8, negrita=(i == 0))
    # Ancho por columna: primero se reserva lo que necesita su palabra más larga
    # (si no, "Servicio" o "Portabilidad" se parten letra por letra) y el resto se
    # reparte en proporción al texto. Sin esto, Word reparte columnas por igual y
    # las celdas largas duplican la altura de la tabla.
    todos = [cabecera] + filas
    minimos: list[float] = []
    for j in range(columnas):
        palabra = max(
            (len(w) for f in todos if j < len(f) for w in f[j].split()), default=1
        )
        minimos.append(min(palabra * 0.19 + 0.45, 5.0))
    restante = max(ANCHO_TEXTO_CM - sum(minimos), 0.0)
    largos = [
        max((len(f[j]) if j < len(f) else 0) for f in todos) for j in range(columnas)
    ]
    pesos = [max(largo - int(ancho / 0.19), 1) for largo, ancho in zip(largos, minimos)]
    total = sum(pesos)
    for j in range(columnas):
        ancho_cm = minimos[j] + restante * pesos[j] / total
        for fila in tabla.rows:
            fila.cells[j].width = Cm(ancho_cm)
    propiedades = tabla._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    propiedades.append(layout)
    for fila in tabla.rows:
        tr_pr = fila._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
    encabezado = tabla.rows[0]._tr.get_or_add_trPr()
    repeticion = OxmlElement("w:tblHeader")
    repeticion.set(qn("w:val"), "true")
    encabezado.append(repeticion)
    hueco = doc.add_paragraph()
    hueco.paragraph_format.space_before = Pt(2)
    hueco.paragraph_format.space_after = Pt(0)
    hueco.paragraph_format.line_spacing = 1.0


def imagen_para(numero: int, inciso: int, pie: str) -> Path | None:
    encontrada = RUTA_IMAGEN.search(pie)
    if encontrada:
        ruta = RAIZ / encontrada.group(1)
        if ruta.exists():
            return ruta
    for carpeta in ("diagramas", "imagenes"):
        for extension in ("png", "jpg", "jpeg"):
            candidatos = sorted(
                (RAIZ / "docs" / carpeta).glob(f"figura-{numero}-{inciso}-*.{extension}")
            )
            if candidatos:
                return candidatos[0]
    return None


def limpiar_pie(texto: str) -> str:
    corte = CORTE_PIE.search(texto)
    if corte:
        texto = texto[: corte.start()]
    return texto.replace("`", "").rstrip()


def agregar_figura(doc: Document, numero: int, inciso: int, pie: str) -> None:
    ruta = imagen_para(numero, inciso, pie)
    if ruta is None:
        parrafo(doc, limpiar_pie(pie), estilo="Pie de figura")
        doc.add_paragraph(
            "Captura pendiente: el pie está listo para pegar la imagen.", style="Nota de armado"
        )
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(ruta), width=Cm(13.5))
    parrafo(doc, limpiar_pie(pie), estilo="Pie de figura")


def es_marca(linea: str) -> bool:
    desnuda = linea.strip()
    if not desnuda:
        return True
    return bool(
        REGLETA.match(desnuda)
        or desnuda.startswith(("|", "```"))
        or SUBTITULO.match(desnuda)
        or FIGURA.match(desnuda)
        or BULLET.match(desnuda)
        or NUMERADA.match(desnuda)
    )


def insertar_bloques(doc: Document, lineas: list[str]) -> None:
    pendiente: list[str] = []

    def volcar() -> None:
        if not pendiente:
            return
        texto = " ".join(p.strip() for p in pendiente)
        pendiente.clear()
        estilo = "Título de tabla" if PIE_TABLA.match(texto) else "Normal"
        parrafo(doc, texto, estilo=estilo)

    i = 0
    while i < len(lineas):
        desnuda = lineas[i].strip()
        if not desnuda or REGLETA.match(desnuda):
            volcar()
            i += 1
            continue
        if desnuda.startswith("```"):
            volcar()
            lenguaje = desnuda[3:].strip()
            i += 1
            bloque: list[str] = []
            while i < len(lineas) and not lineas[i].strip().startswith("```"):
                bloque.append(lineas[i])
                i += 1
            i += 1
            if lenguaje != "mermaid" and bloque:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after = Pt(8)
                p.paragraph_format.line_spacing = 1.0
                for k, fila in enumerate(bloque):
                    if k:
                        p.add_run().add_break()
                    run = p.add_run(fila.rstrip())
                    run.font.name = "Consolas"
                    run.font.size = Pt(8.5)
            continue
        if SUBTITULO.match(desnuda) and len(desnuda) < 120:
            volcar()
            doc.add_heading(desnuda, level=2)
            i += 1
            continue
        figura = FIGURA.match(desnuda)
        if figura:
            volcar()
            pie = [desnuda]
            i += 1
            while i < len(lineas) and not es_marca(lineas[i]):
                pie.append(lineas[i].strip())
                i += 1
            agregar_figura(doc, int(figura.group(1)), int(figura.group(2)), " ".join(pie))
            continue
        if desnuda.startswith("|"):
            volcar()
            filas: list[list[str]] = []
            while i < len(lineas) and lineas[i].strip().startswith("|"):
                filas.append(celdas(lineas[i]))
                i += 1
            if len(filas) > 1 and es_separador(filas[1]):
                filas = [filas[0]] + filas[2:]
            if filas:
                agregar_tabla(doc, filas[0], filas[1:])
            continue
        if BULLET.match(desnuda):
            volcar()
            texto = [BULLET.sub("", desnuda)]
            i += 1
            while i < len(lineas) and not es_marca(lineas[i]):
                texto.append(lineas[i].strip())
                i += 1
            parrafo(doc, " ".join(texto), estilo="List Bullet")
            continue
        if NUMERADA.match(desnuda):
            volcar()
            texto = [NUMERADA.sub("", desnuda, count=1)]
            i += 1
            while i < len(lineas) and not es_marca(lineas[i]):
                texto.append(lineas[i].strip())
                i += 1
            parrafo(doc, " ".join(texto), estilo="List Number")
            continue
        pendiente.append(desnuda)
        i += 1

    volcar()


def lineas_seccion(numero: int) -> list[str]:
    archivo = INFORME / FUENTES[numero]
    recogidas: list[str] = []
    dentro = False
    for linea in archivo.read_text(encoding="utf-8").splitlines():
        titulo = SECCION.match(linea)
        if titulo:
            actual = int(titulo.group(1))
            if dentro and actual != numero:
                break
            dentro = actual == numero
            continue
        if dentro:
            recogidas.append(linea)
    return recogidas


def cuerpo(doc: Document) -> None:
    for numero, titulo in SECCIONES:
        doc.add_heading(f"{numero}. {titulo}", level=1)
        if numero in FUENTES:
            insertar_bloques(doc, lineas_seccion(numero))
        else:
            doc.add_paragraph(
                f"Pendiente: {titulo} — ver docs/informe/informe-consolidado.txt "
                "para el esqueleto y el presupuesto de extensión.",
                style="Nota de armado",
            )
            for sub in SUBSECCIONES_PENDIENTES[numero]:
                doc.add_heading(sub, level=2)
            doc.add_paragraph("[Texto de la sección]", style="Nota de armado")

    doc.add_page_break()
    doc.add_heading("Bibliografía", level=1)
    doc.add_paragraph(
        "Documentación oficial consultada: FastAPI, SQLAlchemy, PostgreSQL 16, "
        "Docker Compose, GitHub Actions, pytest, ruff y Apache JMeter. Repositorio "
        "del proyecto y ejecuciones del pipeline citadas en las secciones 8 y 11."
    )

    for titulo, archivo, nota in ANEXOS:
        doc.add_heading(titulo, level=1)
        if archivo:
            ruta = RAIZ / archivo
            insertar_bloques(doc, ruta.read_text(encoding="utf-8").splitlines())
        if nota:
            doc.add_paragraph(f"Fuente: {nota}.", style="Nota de armado")


def main() -> None:
    doc = Document()
    configurar_estilos(doc)
    propiedades = doc.core_properties
    propiedades.title = "IncidentFlow — Informe técnico (plantilla)"
    propiedades.author = "Grupo 6"
    propiedades.subject = "Proyecto Integrador · DevOps + Verificación y Validación"

    portada(doc)
    doc.add_section(WD_SECTION.NEW_PAGE)
    resumen_e_indice(doc)
    doc.add_section(WD_SECTION.NEW_PAGE)
    cuerpo(doc)

    # Las secciones se configuran al final: cada llamada a add_section reemplaza
    # el sectPr del cuerpo, así que los objetos Section obtenidos antes quedan
    # apuntando a otro elemento.
    secciones = list(doc.sections)
    for indice, seccion in enumerate(secciones):
        preparar_seccion(seccion, None, None)
        if indice == 1:
            aplicar_numeracion(seccion, "lowerRoman", 1)
            configurar_pie(doc, seccion, con_total=False)
        elif indice == 2:
            aplicar_numeracion(seccion, "decimal", 1)
            configurar_pie(doc, seccion)

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    doc.save(SALIDA)
    print(f"Plantilla generada: {SALIDA}")


if __name__ == "__main__":
    main()
