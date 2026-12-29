"""Genera la plantilla del informe IncidentFlow (portada, resumen, índice y cuerpo vacío).

Uso:
    pip install python-docx
    python docs/informe/plantilla/generar_plantilla.py

Salida: docs/informe/plantilla-informe.docx
El documento generado se versiona; este script existe para poder regenerarlo
cuando cambien los títulos de las secciones o el formato.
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
    ("Anexo A. Plan de pruebas", "Pendiente: Karina — docs/pruebas/plan-de-pruebas"),
    ("Anexo B. Matriz de trazabilidad de casos", "Pendiente: Karina — 25+ casos con 9 campos"),
    ("Anexo C. Registro de defectos", "Pendiente: Karina — DEF-001 en adelante"),
    ("Anexo D. Evidencias", "docs/evidencias/ y docs/imagenes/"),
    ("Anexo E. Resultados de JMeter", "Pendiente: Karina — .jmx y gráficos"),
    ("Anexo F. Contrato de la API", "backend/README.md"),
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
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)

    h1 = doc.styles["Heading 1"]
    h1.font.name = "Arial"
    h1.font.size = Pt(14)
    h1.font.bold = True
    h1.font.color.rgb = AZUL
    h1.paragraph_format.space_before = Pt(18)
    h1.paragraph_format.space_after = Pt(8)
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    h2.font.name = "Arial"
    h2.font.size = Pt(12)
    h2.font.bold = True
    h2.font.color.rgb = AZUL
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(4)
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
    pie.paragraph_format.space_after = Pt(10)

    titulo_tabla = doc.styles.add_style("Título de tabla", 1)
    titulo_tabla.font.name = "Arial"
    titulo_tabla.font.size = Pt(9)
    titulo_tabla.font.bold = True
    titulo_tabla.paragraph_format.space_before = Pt(8)
    titulo_tabla.paragraph_format.keep_with_next = True


def preparar_seccion(seccion, numeracion: str | None, inicio: int | None) -> None:
    seccion.page_width = Cm(21)
    seccion.page_height = Cm(29.7)
    seccion.left_margin = Cm(3)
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
    p.paragraph_format.tab_stops.add_tab_stop(Cm(15.5), WD_TAB_ALIGNMENT.RIGHT)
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
        "Docente: [NOMBRE DEL DOCENTE]",
        "[UNIVERSIDAD] · [FACULTAD / CARRERA]",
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
        "El índice se llena con los títulos del documento. Al pegar cada sección, "
        "actualiza el campo para que la numeración de páginas coincida con el contenido.",
        style="Nota de armado",
    )
    nota.paragraph_format.space_before = Pt(6)


def subsecciones_de(numero: int) -> list[str]:
    if numero in SUBSECCIONES_PENDIENTES:
        return SUBSECCIONES_PENDIENTES[numero]
    archivo = INFORME / FUENTES[numero]
    texto = archivo.read_text(encoding="utf-8")
    patron = re.compile(rf"^({numero}\.\d+)\s+(.+)$")
    encontrados = []
    for linea in texto.splitlines():
        m = patron.match(linea)
        if m:
            encontrados.append(f"{m.group(1)} {m.group(2).strip()}")
    return encontrados


def cuerpo(doc: Document) -> None:
    for numero, titulo in SECCIONES:
        doc.add_heading(f"{numero}. {titulo}", level=1)
        if numero in FUENTES:
            nota = (
                f"Pegar aquí el contenido de §{numero} desde "
                f"docs/informe/{FUENTES[numero]} y borrar esta nota."
            )
        else:
            nota = (
                f"Pendiente: {titulo} — ver docs/informe/informe-consolidado.txt "
                "para el esqueleto y el presupuesto de extensión."
            )
        doc.add_paragraph(nota, style="Nota de armado")
        for sub in subsecciones_de(numero):
            doc.add_heading(sub, level=2)
        doc.add_paragraph(
            "[Texto de la sección]", style="Nota de armado"
        )

    doc.add_page_break()
    doc.add_heading("Bibliografía", level=1)
    doc.add_paragraph(
        "Documentación oficial consultada: FastAPI, SQLAlchemy, PostgreSQL 16, "
        "Docker Compose, GitHub Actions, pytest, ruff y Apache JMeter. Repositorio "
        "del proyecto y ejecuciones del pipeline citadas en las secciones 8 y 11.",
    )

    for titulo, fuente in ANEXOS:
        doc.add_heading(titulo, level=1)
        doc.add_paragraph(f"Fuente: {fuente}.", style="Nota de armado")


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
