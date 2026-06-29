from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

DOCX = Path("Informe_Final_Proyectos_Productivos_FONCODES.docx")

BLUE = "002D64"
GOLD = "DA971D"
TEAL = "007577"
GRAY = "B3B4B5"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_text(cell, text, bold=False, color="1F2933", size=8.5):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    r.bold = bold
    r.font.name = "Segoe UI"
    r.font.size = Pt(size)
    r.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def style_table(table, header=True):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    try:
        table.style = "Table Grid"
    except Exception:
        pass
    for ri, row in enumerate(table.rows):
        for cell in row.cells:
            if ri == 0 and header:
                set_cell_shading(cell, BLUE)
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.bold = True
                        r.font.color.rgb = RGBColor(255, 255, 255)
                        r.font.name = "Segoe UI Semibold"
                        r.font.size = Pt(8.5)
            elif ri % 2 == 0:
                set_cell_shading(cell, "F7FAFC")
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for r in p.runs:
                    r.font.name = "Segoe UI"
                    if r.font.size is None:
                        r.font.size = Pt(8.5)


def format_body(p):
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.08
    for r in p.runs:
        r.font.name = "Segoe UI"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(31, 41, 51)


def format_heading(p):
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    for r in p.runs:
        r.font.name = "Segoe UI Semibold"
        r.font.size = Pt(13)
        r.font.color.rgb = RGBColor.from_string(BLUE)
        r.bold = True


def remove_para(p):
    p._element.getparent().remove(p._element)


def add_paragraph_after(anchor, text="", style=None):
    p = doc.add_paragraph(text, style=style)
    anchor._p.addnext(p._p)
    return p


def move_table_after(anchor, table):
    anchor._p.addnext(table._tbl)
    return table


def find_heading(prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    return None


def replace_paragraph_containing(fragment, text):
    for p in doc.paragraphs:
        if fragment in p.text:
            p.text = text
            format_body(p)
            return p
    return None


doc = Document(DOCX)

# Headings
for p in doc.paragraphs:
    t = p.text.strip()
    if t == "Resumen ejecutivo" or (len(t) > 2 and t[0].isdigit() and ". " in t[:5]):
        format_heading(p)

# Executive summary and result callout
replace_paragraph_containing(
    "El presente trabajo final desarrolla un caso",
    "El presente trabajo final desarrolla un caso de inteligencia de negocios aplicado a la gestión pública, orientado al análisis de proyectos productivos Haku Wiñay / Noa Jayatai de FONCODES. El dashboard integra datos oficiales de proyectos por corte trimestral y una dimensión ubigeo con variables de pobreza y vulnerabilidad. En el último corte disponible (2026T1) se identifican 2,878 proyectos, 490,745 hogares atendidos, S/ 2,580.3 millones de monto aprobado, 23 departamentos y 811 distritos intervenidos. El aporte principal no es solo visualizar datos, sino convertirlos en criterios de priorización territorial, seguimiento presupuestal y focalización de intervenciones rurales.",
)

if len(doc.tables) > 1:
    set_cell_text(
        doc.tables[1].cell(0, 0),
        "Resultado principal\nSe construyó un dashboard de análisis con siete vistas: Inicio, Resumen Ejecutivo, Análisis Territorial, Análisis Temporal, Priorización, Huánuco y Conclusiones. El tablero permite observar que la intervención al 2026T1 alcanza 490,745 hogares en 811 distritos, con alta concentración en Cajamarca, Ayacucho, Huancavelica, Puno y Loreto. También evidencia que Huánuco concentra 29,857 hogares y 180 proyectos, por lo que requiere seguimiento específico por provincia y distrito.",
        False,
        "1F2933",
        9,
    )

replace_paragraph_containing(
    "La fuente principal utilizada fue el dataset",
    "La fuente principal utilizada fue el dataset de Proyectos Productivos de FONCODES, asociado a Haku Wiñay / Noa Jayatai y publicado en plataformas oficiales de datos abiertos. El análisis trabajó nueve archivos trimestrales desde 2024T1 hasta 2026T1. Como complemento territorial se incorporó una tabla de ubigeos distritales con pobreza total, pobreza extrema, vulnerabilidad alimentaria, IDH y coordenadas. El servicio WMS de GEO PERÚ fue revisado como referencia geográfica, pero no se usó como tabla principal porque el servicio WFS se encuentra deshabilitado.",
)

replace_paragraph_containing(
    "Durante la fase de transformación",
    "Durante la fase de transformación se aplicaron buenas prácticas de preparación de datos: lectura de archivos con codificación mixta, estandarización de campos territoriales, construcción del ubigeo distrital a partir de UBIGEO_TOTAL, creación de periodo de corte, identificación del último snapshot, conversión de montos y hogares a valores numéricos, y construcción de dimensiones de territorio, periodo, proyecto, etapa y unidad territorial. Esta preparación permite segmentar sin perder consistencia entre filtros, KPIs y visualizaciones.",
)

# Section 8: remove generic paragraphs between heading 8 and heading 9.
h8 = find_heading("8.")
h9 = find_heading("9.")
if h8 and h9:
    deleting = False
    for p in list(doc.paragraphs):
        if p._element is h8._element:
            deleting = True
            continue
        if p._element is h9._element:
            deleting = False
        if deleting and p.text.strip():
            remove_para(p)

    anchor = h8
    result_paragraphs = [
        ("Alcance nacional del último corte: ", "al 2026T1 se registran 2,878 proyectos productivos, 490,745 hogares atendidos, S/ 2,580.3 millones de monto aprobado, 23 departamentos y 811 distritos intervenidos. Esta cifra debe interpretarse como estado del corte, no como suma histórica de todos los snapshots."),
        ("Concentración territorial: ", "los cinco departamentos con mayor número de hogares atendidos (Cajamarca, Ayacucho, Huancavelica, Puno y Loreto) concentran aproximadamente 42.1% de los hogares y 41.6% de los proyectos del corte 2026T1. Esto confirma que la intervención no se distribuye de manera uniforme, sino que responde a patrones de focalización territorial."),
        ("Lectura financiera: ", "la inversión promedio referencial se aproxima a S/ 5,258 por hogar atendido en el último corte. Este indicador permite comparar eficiencia relativa entre territorios, siempre considerando que los montos aprobados dependen de tipo de intervención, geografía, dispersión y costos operativos."),
        ("Priorización social: ", "los distritos intervenidos presentan una pobreza promedio cercana a 44.9% y pobreza extrema promedio de 22.7%. Además, 522 distritos intervenidos se ubican en prioridad alta bajo el criterio de pobreza total igual o superior a 40%. Esto refuerza la pertinencia social del programa y permite ordenar territorios para seguimiento."),
        ("Enfoque Huánuco: ", "Huánuco ocupa el sexto lugar nacional por hogares atendidos, con 29,857 hogares, 180 proyectos, 47 distritos intervenidos y S/ 152.1 millones de monto aprobado. Sus provincias con mayor cobertura son Huánuco, Pachitea, Huamalíes, Leoncio Prado y Ambo."),
    ]
    for label, text in reversed(result_paragraphs):
        p = add_paragraph_after(anchor, "")
        r = p.add_run(label)
        r.bold = True
        r.font.color.rgb = RGBColor.from_string(BLUE)
        p.add_run(text)
        format_body(p)

    t = doc.add_table(rows=1, cols=2)
    hdr = t.rows[0].cells
    set_cell_text(hdr[0], "Indicador clave 2026T1", True, "FFFFFF")
    set_cell_text(hdr[1], "Valor analítico", True, "FFFFFF")
    for a, b in [
        ("Proyectos productivos", "2,878 proyectos"),
        ("Hogares atendidos", "490,745 hogares"),
        ("Monto aprobado", "S/ 2,580.3 millones"),
        ("Cobertura territorial", "23 departamentos y 811 distritos"),
        ("Concentración top 5 departamentos", "42.1% de hogares atendidos"),
        ("Huánuco", "29,857 hogares, 180 proyectos y 47 distritos"),
        ("Pobreza promedio en distritos intervenidos", "44.9% pobreza total y 22.7% pobreza extrema"),
    ]:
        row = t.add_row().cells
        set_cell_text(row[0], a, False, BLUE)
        set_cell_text(row[1], b)
    style_table(t)
    # Move the table after the last result paragraph.
    paragraphs_now = list(doc.paragraphs)
    h9_index = next((i for i, p in enumerate(paragraphs_now) if p._element is h9._element), None)
    last_result = paragraphs_now[h9_index - 1] if h9_index and h9_index > 0 else h8
    move_table_after(last_result, t)

# Section 9 intro.
h9 = find_heading("9.")
if h9:
    # Remove corrupted intro if present immediately after heading.
    for p in list(doc.paragraphs):
        if "Las decisiones propuestas se orientan" in p.text:
            remove_para(p)
            break
    intro = add_paragraph_after(
        h9,
        "Las decisiones propuestas se orientan a convertir el dashboard en una herramienta de gestión. Cada decisión debe apoyarse en filtros por periodo de corte, territorio y tipo de proyecto, para evitar lecturas acumuladas incorrectas y para comparar territorios bajo criterios homogéneos.",
    )
    format_body(intro)

# Decision matrix table (4 columns) if present.
for t in doc.tables:
    if len(t.columns) == 4 and t.rows[0].cells[0].text.strip().lower().startswith("decisi"):
        headers = ["Decisión prioritaria", "Evidencia del análisis", "Acción recomendada", "Indicador de seguimiento"]
        for c, h in zip(t.rows[0].cells, headers):
            set_cell_text(c, h, True, "FFFFFF")
        data = [
            ("Priorizar territorios con alta pobreza y menor cobertura relativa", "522 distritos intervenidos se clasifican como prioridad alta; pobreza promedio distrital: 44.9%.", "Cruzar ranking distrital con pobreza, pobreza extrema y hogares atendidos para definir cartera de seguimiento.", "Distritos alta prioridad atendidos / distritos alta prioridad identificados."),
            ("Monitorear concentración territorial", "Top 5 departamentos concentran 42.1% de hogares y 41.6% de proyectos.", "Evaluar si la concentración responde a brechas territoriales o a restricciones operativas; revisar departamentos con menor presencia.", "Participación de hogares por departamento y variación trimestral."),
            ("Gestionar eficiencia referencial de inversión", "Promedio nacional estimado: S/ 5,258 por hogar; Huánuco: S/ 5,093 por hogar.", "Comparar inversión por hogar por departamento, tipo de proyecto y geografía antes de emitir juicios de eficiencia.", "Monto aprobado / hogares atendidos, segmentado por territorio y subtipo."),
            ("Fortalecer seguimiento regional en Huánuco", "Huánuco concentra 29,857 hogares, 180 proyectos y 47 distritos.", "Usar la vista Huánuco para priorizar provincias con mayor cobertura y contrastarlas con pobreza/vulnerabilidad.", "Hogares, proyectos y distritos por provincia de Huánuco."),
            ("Evitar doble conteo por snapshots", "Los nueve archivos son cortes trimestrales; sumar periodos puede inflar beneficiarios.", "Usar medidas de último corte para estado actual y series temporales solo para evolución.", "Indicadores filtrados por FechaCorte y flag de último corte."),
        ]
        while len(t.rows) < len(data) + 1:
            t.add_row()
        for i, row_data in enumerate(data, start=1):
            for c, text in zip(t.rows[i].cells, row_data):
                set_cell_text(c, text)
        style_table(t)
        break

# Conclusions and recommendations.
replacements = {
    "El proyecto permitió demostrar un flujo completo": "El proyecto demuestra un flujo completo de inteligencia de negocios aplicado a gestión pública: extracción, limpieza, modelado, visualización y generación de criterios de decisión territorial en Power BI.",
    "El dashboard transforma registros administrativos": "El dashboard transforma registros administrativos en información estratégica para seguimiento territorial, permitiendo identificar concentración de intervención, cobertura distrital, evolución temporal y priorización social.",
    "El análisis por departamento": "El análisis por departamento, provincia y distrito fortalece la focalización pública al mostrar que la cobertura se concentra en territorios específicos y que dicha concentración debe contrastarse con pobreza, vulnerabilidad y brechas rurales.",
    "La inclusión de una página específica": "La inclusión de una página específica para Huánuco convierte el tablero en una herramienta útil para gestión regional, pues permite revisar 29,857 hogares, 180 proyectos y 47 distritos desde una lectura local.",
    "La navegación por páginas": "La navegación por páginas, filtros y KPIs mejora la experiencia de usuario y facilita que equipos técnicos, decisores y docentes interpreten los hallazgos sin depender de consultas manuales.",
    "Actualizar periódicamente": "Actualizar periódicamente el dataset y mantener un control explícito de periodo de corte; el estado actual debe reportarse con el último snapshot disponible y las series temporales deben usarse solo para evolución.",
    "Complementar la base": "Complementar la base de proyectos con capas georreferenciadas descargables cuando GEO PERÚ habilite servicios tabulares o descargas de atributos; mientras tanto, usar el WMS solo como referencia visual.",
    "Incorporar variables": "Mantener e incrementar variables de pobreza, vulnerabilidad, ruralidad, accesibilidad y brechas productivas para pasar de un tablero descriptivo a un instrumento de priorización territorial.",
    "Publicar el tablero": "Publicar el tablero en Power BI Service con permisos por rol, actualización programada y una página de definiciones metodológicas para asegurar uso institucional consistente.",
    "Documentar medidas": "Documentar medidas DAX, transformaciones de Power Query, fuentes, supuestos y limitaciones para garantizar trazabilidad y reproducibilidad del análisis.",
}
for fragment, text in replacements.items():
    replace_paragraph_containing(fragment, text)

# Indicator table additions.
if len(doc.tables) > 5:
    t = doc.tables[5]
    existing = {row.cells[0].text.strip() for row in t.rows}
    for a, b in [
        ("Hogares último corte", "Representa el estado actual del programa y evita sumar snapshots trimestrales."),
        ("Inversión promedio por hogar", "Permite comparar esfuerzo financiero referencial entre territorios y tipos de intervención."),
        ("Pobreza promedio distritos intervenidos", "Ayuda a validar si la cobertura está alineada con necesidades sociales."),
        ("Prioridad social", "Clasifica distritos para orientar seguimiento y focalización futura."),
        ("Hogares Huánuco", "Permite analizar el aporte regional/local dentro del contexto nacional."),
    ]:
        if a not in existing:
            row = t.add_row().cells
            set_cell_text(row[0], a, False, BLUE)
            set_cell_text(row[1], b)
    style_table(t)

for t in doc.tables:
    style_table(t)

# Remove the older two-column decision table because the richer four-column
# matrix now carries the decision logic.
for t in list(doc.tables):
    if len(t.columns) == 2 and t.rows and t.rows[0].cells[0].text.strip() == "Decisión":
        t._element.getparent().remove(t._element)
        break

# Keep the 2026T1 indicator table on one page by removing the last row; the
# poverty evidence remains in the narrative and decision matrix.
for t in doc.tables:
    if len(t.columns) == 2 and t.rows and "Indicador clave 2026T1" in t.rows[0].cells[0].text:
        for row in list(t.rows):
            if row.cells[0].text.strip().startswith("Pobreza promedio"):
                row._tr.getparent().remove(row._tr)
                break

for section in doc.sections:
    footer = section.footer.paragraphs[0]
    footer.text = "Informe final - Haku Wiñay / Noa Jayatai | FONCODES / MIDIS | Elaboración propia en Power BI"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in footer.runs:
        r.font.name = "Segoe UI"
        r.font.size = Pt(8)
        r.font.color.rgb = RGBColor.from_string(GRAY)

doc.save(DOCX)
print(f"updated {DOCX}")
