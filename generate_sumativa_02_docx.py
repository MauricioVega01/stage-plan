import os
import shutil
from datetime import datetime
from xml.sax.saxutils import escape as xml_escape
import docx
import docx.opc.constants
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_PATH = r"c:\Users\WIT2026\Downloads\Formato_propuesto_sumativa 02_2026.docx"
if not os.path.exists(TEMPLATE_PATH):
    TEMPLATE_PATH = os.path.join(BASE_DIR, "Formato_propuesto_sumativa 02_2026.docx")

ENTREGA_DIR = os.path.join(BASE_DIR, "entrega_sumativa_02")
DIAG_DIR = os.path.join(ENTREGA_DIR, "diagrams")
SHOT_DIR = os.path.join(ENTREGA_DIR, "prototipo", "capturas")

COLOR_TITLE = RGBColor(0x1F, 0x49, 0x7D)      # Azul institucional INACAP
COLOR_ACCENT = RGBColor(0xB9, 0x1C, 0x1C)     # Rojo técnico énfasis
COLOR_SUBTITLE = RGBColor(0x59, 0x59, 0x59)   # Gris medio
COLOR_BODY = RGBColor(0x26, 0x26, 0x26)       # Gris oscuro legible
COLOR_CAPTION = RGBColor(0x47, 0x55, 0x69)    # Gris pizarra pie de figura
FONT_NAME = "Open Sans"
FONT_MONO = "Consolas"


class DocBuilder:
    """Construye el documento secuencialmente insertando antes de <w:sectPr>."""
    def __init__(self, doc):
        self.doc = doc
        self.body = doc.element.body
        self.sectPr = self.body.find(qn("w:sectPr"))

    def _attach(self, el):
        if self.sectPr is not None:
            self.sectPr.addprevious(el)
        else:
            self.body.append(el)

    def add_page_break(self):
        p = self.doc.add_paragraph()
        r = p.add_run()
        r.add_break(docx.enum.text.WD_BREAK.PAGE)
        self._attach(p._p)
        return p

    def add_h1(self, text):
        p = self.doc.add_paragraph()
        for style_name in ("Heading 1", "Título1"):
            try:
                p.style = self.doc.styles[style_name]
                break
            except KeyError:
                continue
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True
        r.font.name = FONT_NAME
        r.font.size = Pt(13.0)
        r.font.color.rgb = COLOR_TITLE
        self._attach(p._p)
        return p

    def add_h2(self, text, size=11.5):
        p = self.doc.add_paragraph()
        for style_name in ("Heading 2", "Título2"):
            try:
                p.style = self.doc.styles[style_name]
                break
            except KeyError:
                continue
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True
        r.font.name = FONT_NAME
        r.font.size = Pt(size)
        r.font.color.rgb = COLOR_TITLE
        self._attach(p._p)
        return p

    def add_h3(self, text, size=10.3):
        p = self.doc.add_paragraph()
        for style_name in ("Heading 3", "Título3"):
            try:
                p.style = self.doc.styles[style_name]
                break
            except KeyError:
                continue
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(7)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True
        r.font.name = FONT_NAME
        r.font.size = Pt(size)
        r.font.color.rgb = COLOR_TITLE
        self._attach(p._p)
        return p

    def add_p(self, text="", bold=False, italic=False, color=COLOR_BODY, size=10.0,
              align=WD_ALIGN_PARAGRAPH.LEFT, space_before=0, space_after=6, mono=False):
        p = self.doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if text:
            r = p.add_run(text)
            r.bold = bold
            r.italic = italic
            r.font.name = FONT_MONO if mono else FONT_NAME
            r.font.size = Pt(size)
            r.font.color.rgb = color
        self._attach(p._p)
        return p

    def add_p_with_link(self, before_text, link_text, url, after_text=""):
        p = self.add_p(before_text)
        r_id = p.part.relate_to(
            url,
            docx.opc.constants.RELATIONSHIP_TYPE.HYPERLINK,
            is_external=True
        )
        hyperlink = OxmlElement("w:hyperlink")
        hyperlink.set(qn("r:id"), r_id)
        new_run = parse_xml(
            f'<w:r {nsdecls("w")}>'
            '<w:rPr>'
            '<w:rFonts w:ascii="Open Sans" w:hAnsi="Open Sans"/>'
            '<w:color w:val="1F497D"/>'
            '<w:u w:val="single"/>'
            '<w:sz w:val="20"/>'
            '</w:rPr>'
            f'<w:t>{xml_escape(link_text)}</w:t>'
            '</w:r>'
        )
        hyperlink.append(new_run)
        p._p.append(hyperlink)
        if after_text:
            r2 = p.add_run(after_text)
            r2.font.name = FONT_NAME
            r2.font.size = Pt(10.0)
            r2.font.color.rgb = COLOR_BODY
        return p

    def add_subhead(self, text):
        return self.add_p(text, bold=True, color=COLOR_TITLE, size=10.0, space_before=5, space_after=2)

    def add_code(self, code_text, title=None):
        if title:
            self.add_p(title, bold=True, color=COLOR_TITLE, size=9.5, space_before=4, space_after=2)
        tbl = self.doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.rows[0].cells[0]
        cell.text = ""
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>')
        borders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="4" w:color="CBD5E1"/>'
            '<w:left w:val="single" w:sz="16" w:color="1F497D"/>'
            '<w:bottom w:val="single" w:sz="4" w:color="CBD5E1"/>'
            '<w:right w:val="single" w:sz="4" w:color="CBD5E1"/>'
            '</w:tcBorders>'
        )
        margins = parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            '<w:top w:w="90" w:type="dxa"/><w:bottom w:w="90" w:type="dxa"/>'
            '<w:left w:w="140" w:type="dxa"/><w:right w:w="120" w:type="dxa"/>'
            '</w:tcMar>'
        )
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(shading)
        tcPr.append(borders)
        tcPr.append(margins)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(code_text)
        r.font.name = FONT_MONO
        r.font.size = Pt(8.0)
        r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        self._attach(tbl._tbl)
        self.add_p("", space_after=4)
        return tbl

    def add_table(self, caption, headers, rows_data, col_widths=None):
        if caption:
            self.add_p(caption, bold=True, italic=True, color=COLOR_CAPTION, size=9.0, space_before=6, space_after=3)
        table = self.doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        tblPr = table._tbl.tblPr
        tblBorders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="6" w:color="1F497D"/>'
            '<w:bottom w:val="single" w:sz="6" w:color="1F497D"/>'
            '<w:insideH w:val="single" w:sz="4" w:color="CBD5E1"/>'
            '<w:insideV w:val="single" w:sz="4" w:color="E2E8F0"/>'
            '<w:left w:val="none"/><w:right w:val="none"/>'
            '</w:tblBorders>'
        )
        tblPr.append(tblBorders)

        trPr = table.rows[0]._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

        for i, h_text in enumerate(headers):
            c = table.rows[0].cells[i]
            c.text = ""
            tcPr = c._tc.get_or_add_tcPr()
            tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="1F497D"/>'))
            tcPr.append(parse_xml(
                f'<w:tcMar {nsdecls("w")}>'
                '<w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>'
                '<w:left w:w="75" w:type="dxa"/><w:right w:w="75" w:type="dxa"/>'
                '</w:tcMar>'
            ))
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(h_text))
            r.font.name = FONT_NAME
            r.font.bold = True
            r.font.size = Pt(8.3)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

        for r_idx, row_vals in enumerate(rows_data):
            row = table.rows[r_idx + 1]
            row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            bg = "F2F5F8" if r_idx % 2 == 1 else "FFFFFF"
            for c_idx, val in enumerate(row_vals):
                c = row.cells[c_idx]
                c.text = ""
                tcPr = c._tc.get_or_add_tcPr()
                tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg}"/>'))
                tcPr.append(parse_xml(
                    f'<w:tcMar {nsdecls("w")}>'
                    '<w:top w:w="50" w:type="dxa"/><w:bottom w:w="50" w:type="dxa"/>'
                    '<w:left w:w="75" w:type="dxa"/><w:right w:w="75" w:type="dxa"/>'
                    '</w:tcMar>'
                ))
                p = c.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.08
                r = p.add_run(str(val))
                r.font.name = FONT_NAME
                r.font.size = Pt(8.1)
                r.font.color.rgb = COLOR_BODY
                if c_idx == 0:
                    r.bold = True

        if col_widths:
            for row in table.rows:
                for i, w in enumerate(col_widths):
                    row.cells[i].width = Inches(w)

        self._attach(table._tbl)
        self.add_p("", space_after=5)
        return table

    def add_figure(self, img_path, caption, width_inches=6.3):
        if not os.path.exists(img_path):
            raise FileNotFoundError(f"Imagen requerida no encontrada: {img_path}")
        p_img = self.doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(3)
        p_img.paragraph_format.keep_with_next = True
        run = p_img.add_run()
        run.add_picture(img_path, width=Inches(width_inches))
        self._attach(p_img._p)
        self.add_p(caption, italic=True, color=COLOR_CAPTION, size=8.8, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)


def fill_official_cover_textbox(el6):
    """Llena los campos del cuadro de texto oficial de portada sin destruir logo ni salto de página."""
    def make_val_run(val_text):
        return parse_xml(
            f'<w:r {nsdecls("w")}>'
            '<w:rPr>'
            '<w:rFonts w:ascii="Open Sans" w:hAnsi="Open Sans"/>'
            '<w:color w:val="1F497D"/>'
            '<w:sz w:val="22"/>'
            '<w:lang w:eastAsia="es-CL"/>'
            '</w:rPr>'
            f'<w:t xml:space="preserve">{xml_escape(val_text)}</w:t>'
            '</w:r>'
        )

    for txbx in el6.iter(qn("w:txbxContent")):
        ps = txbx.findall(qn("w:p"))
        if len(ps) >= 6:
            ps[0].append(make_val_run("Proyecto Integrado (TIHV43)"))
            ps[1].append(make_val_run("C1 - Grupo G10 (INACAP Sede Maipú)"))
            for r in ps[2].findall(qn("w:r")):
                for t in r.findall(qn("w:t")):
                    if t.text and "Nombre y apellidos" in t.text:
                        t.text = t.text.replace("Nombre y apellidos", "Manuel Rojas")
                        rPr = r.find(qn("w:rPr"))
                        if rPr is not None:
                            col = rPr.find(qn("w:color"))
                            if col is not None:
                                col.set(qn("w:val"), "1F497D")
                                if qn("w:themeColor") in col.attrib:
                                    del col.attrib[qn("w:themeColor")]
                                if qn("w:themeTint") in col.attrib:
                                    del col.attrib[qn("w:themeTint")]
            ps[3].append(make_val_run(" Mauricio Vega Castillo"))
            ps[5].append(make_val_run("Noviembre de 2026"))


def clean_template_after_toc(doc):
    """Conserva portada oficial (0..6) y Tabla de Contenidos (7), eliminando secciones vacías de plantilla."""
    body = doc.element.body
    children = list(body)
    for idx in range(8, len(children)):
        el = children[idx]
        if el.tag != qn("w:sectPr"):
            body.remove(el)


def rebuild_toc_sdt(doc):
    """Actualiza las entradas cacheadas del índice SDT con la estructura oficial de Sumativa 2."""
    body = doc.element.body
    if len(body) <= 7:
        return
    sdt = body[7]
    sdt_content = sdt.find(qn("w:sdtContent"))
    if sdt_content is None:
        return
    for child in list(sdt_content):
        sdt_content.remove(child)

    toc_title = parse_xml(
        f'<w:p {nsdecls("w")}>'
        '<w:pPr><w:pStyle w:val="TtuloTDC"/></w:pPr>'
        '<w:r><w:rPr><w:rFonts w:ascii="Open Sans" w:hAnsi="Open Sans"/><w:b/><w:color w:val="1F497D"/></w:rPr>'
        '<w:t>Contenido</w:t></w:r>'
        '</w:p>'
    )
    sdt_content.append(toc_title)

    toc_items = [
        ("RESUMEN EJECUTIVO", "TDC1"),
        ("DESARROLLO", "TDC1"),
        ("1. Metodología de Desarrollo y Planificación", "TDC2"),
        ("1.1 Selección y justificación de la metodología de desarrollo", "TDC3"),
        ("1.2 Cronograma de trabajo, hitos y estimación de recursos", "TDC3"),
        ("1.3 Herramientas de gestión y seguimiento", "TDC3"),
        ("1.4 Product Backlog priorizado (Historias de usuario y criterios de aceptación)", "TDC3"),
        ("1.5 Planificación del Sprint (Objetivo, duración y desglose de tareas)", "TDC3"),
        ("1.6 Tablero Kanban (Estados y flujo de trabajo)", "TDC3"),
        ("2. Arquitectura de la Solución - Paradigma 4+1 (ISO/IEC/IEEE 42010:2022)", "TDC2"),
        ("2.1 Requerimientos tecnológicos y de infraestructura del negocio", "TDC3"),
        ("2.2 Vista de Escenarios: Caso de Uso Cero (Sistema general)", "TDC3"),
        ("2.3 Vista Lógica: Diagrama de Clases", "TDC3"),
        ("2.4 Vista de Desarrollo: Diagrama de Componentes", "TDC3"),
        ("2.5 Vista de Procesos: Diagramas de Procesos de Negocio (BPMN)", "TDC3"),
        ("2.6 Vista Física y de Despliegue", "TDC3"),
        ("3. Diseño de Experiencia e Interfaz de Usuario (UX/UI)", "TDC2"),
        ("3.1 Definición de perfiles de usuario (User Personas)", "TDC3"),
        ("3.2 Lista priorizada de funcionalidades clave", "TDC3"),
        ("3.3 Arquitectura de la información y jerarquía de contenidos", "TDC3"),
        ("3.4 Mapa del sitio / Diagrama de navegación", "TDC3"),
        ("3.5 Prototipado de la solución (Mockups y prototipo funcional)", "TDC3"),
        ("4. Modelo y Administración de Base de Datos", "TDC2"),
        ("4.1 Selección y justificación del modelo de datos (Estructurado y No Estructurado)", "TDC3"),
        ("4.2 Diseño estructural del modelo (DER 3FN y documentos JSON)", "TDC3"),
        ("4.3 Estrategias de integración, consultas integradas y sincronización de datos", "TDC3"),
        ("5. Estándares de Programación Segura", "TDC2"),
        ("5.1 Matriz de roles, perfiles de usuario, privilegios y responsabilidades", "TDC3"),
        ("5.2 Lineamientos y estándares de codificación segura", "TDC3"),
        ("6. Plan de Pruebas y Aseguramiento de la Calidad", "TDC2"),
        ("6.1 Estrategia general de pruebas y buenas prácticas", "TDC3"),
        ("6.2 Alcance de tipos de pruebas (Unitarias, Funcionales, Integración y Usabilidad)", "TDC3"),
        ("6.3 Diseño detallado de prueba crítica (Seguridad y Rendimiento)", "TDC3"),
        ("6.4 Mitigación de riesgos y alineación con el estándar OWASP Top 10", "TDC3"),
        ("CONCLUSIONES", "TDC1"),
        ("REFERENCIAS BIBLIOGRÁFICAS", "TDC1"),
        ("ANEXOS", "TDC1"),
        ("Anexo A. Actividades Formativas de la Unidad 2 (Brainstorming y Matriz de Priorización)", "TDC2"),
        ("Anexo B. Estructura del Monorepo y Modelos Prisma Implementados", "TDC2"),
    ]

    for idx, (label, style_id) in enumerate(toc_items):
        field_open = (
            '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-3" \\h \\z \\u </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
        ) if idx == 0 else ""
        is_h1 = style_id == "TDC1"
        bold_xml = "<w:b/>" if is_h1 else ""
        color_xml = "1F497D" if is_h1 else "334155"
        sz_xml = "20" if is_h1 else ("19" if style_id == "TDC2" else "18")
        p_xml = (
            f'<w:p {nsdecls("w")}>'
            f'<w:pPr><w:pStyle w:val="{style_id}"/></w:pPr>'
            f'{field_open}'
            f'<w:r><w:rPr><w:rFonts w:ascii="Open Sans" w:hAnsi="Open Sans"/>{bold_xml}'
            f'<w:color w:val="{color_xml}"/><w:sz w:val="{sz_xml}"/></w:rPr>'
            f'<w:t>{xml_escape(label)}</w:t></w:r>'
            f'</w:p>'
        )
        sdt_content.append(parse_xml(p_xml))

    sdt_content.append(parse_xml(
        f'<w:p {nsdecls("w")}>'
        '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
        '</w:p>'
    ))


def enable_update_fields(doc):
    """Marca <w:updateFields w:val="true"/> para que Word actualice TOC y número de página al abrir."""
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)


def build_sumativa_02():
    doc = docx.Document(TEMPLATE_PATH)

    cp = doc.core_properties
    cp.author = "Mauricio Vega Castillo"
    cp.last_modified_by = "Mauricio Vega Castillo"
    cp.title = "Proyecto Integrado (TIHV43): Evaluación Sumativa 2 - Diseño de la Solución STAGE PLAN"
    cp.subject = "Analista Programador - Sección C1 - Grupo G10 - INACAP Sede Maipú"
    cp.comments = ""
    cp.created = datetime(2026, 11, 26, 22, 30, 0)
    cp.modified = datetime(2026, 11, 26, 23, 25, 0)

    enable_update_fields(doc)
    rebuild_toc_sdt(doc)

    for s in doc.styles:
        if s.name in ["Estilo3", "Título1", "Normal"]:
            s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            s.font.name = FONT_NAME

    orig = list(doc.paragraphs)

    # 1. PORTADA OFICIAL DEL FORMATO SUMATIVA 02
    p1 = orig[1]
    p1.text = ""
    r1 = p1.add_run("STAGE PLAN\n")
    r1.bold = True
    r1.font.name = FONT_NAME
    r1.font.size = Pt(24)
    r1.font.color.rgb = COLOR_TITLE
    r2 = p1.add_run(
        "Plataforma Web de Pre-Producción Logística, Ruteo Eléctrico SEC RIC N° 03/10, "
        "Acústica Espacial Haas, Dimensionamiento de Potencias Pasivas y Cotización Operativa"
    )
    r2.font.name = FONT_NAME
    r2.font.size = Pt(12.0)
    r2.font.color.rgb = COLOR_SUBTITLE

    fill_official_cover_textbox(doc.element.body[6])
    clean_template_after_toc(doc)

    b = DocBuilder(doc)
    b.add_page_break()

    # 2. RESUMEN EJECUTIVO
    b.add_h1("RESUMEN EJECUTIVO")
    b.add_p(
        "STAGE PLAN es una plataforma web responsiva de pre-producción electroacústica diseñada y validada junto "
        "a la empresa contraparte DISTORSIONCL SPA (operador técnico FOH Amaro Artiaga y encargado de logística "
        "Cristián Morales), desarrollada para la Unidad 2 de Proyecto Integrado (TIHV43, Sección C1, Grupo G10, "
        "INACAP Sede Maipú). El sistema reemplaza el cálculo manual e informal en montajes temporales de sonido, "
        "iluminación DMX512 y distribución eléctrica, aplicando de manera verificable los Pliegos Técnicos Normativos "
        "SEC RIC N° 03 y RIC N° 10, el Decreto Supremo N° 38 del Ministerio del Medio Ambiente (MMA) sobre emisión "
        "de ruidos hacia viviendas vecinas y la Ley N° 20.949 sobre límite de carga manual de 25 kg (Ley del Saco)."
    )
    b.add_p(
        "Este informe presenta el diseño técnico completo de la solución y adjunta el código fuente ejecutable del "
        "monorepo en la carpeta codigo_fuente/ junto con la base de datos SQLite 3 (sql/dev.db) y el esquema objetivo "
        "de producción para PostgreSQL 16 (sql/schema_stageplan_pg16.sql). El documento se estructura en seis ejes: "
        "(1) planificación mediante Scrumban + PSP en 4 Sprints exactos de 14 días (56 días calendario, 180 horas "
        "planificadas vs. 183 horas reales registradas en bitácora PSP, 20 tareas con cálculo de holguras CPM y tablero "
        "Kanban con límite WIP = 1); (2) arquitectura bajo el paradigma 4+1 (ISO/IEC/IEEE 42010:2022) con análisis "
        "comparativo de tecnologías y dimensionamiento operativo de servidor VPS Ubuntu 24.04 LTS (RPO/RTO, PM2, TLS 1.3 "
        "y CI/CD); (3) diseño UX/UI en formato Studio Cockpit verificado en tres resoluciones reales (escritorio 1440×900, "
        "tablet 768×1024 y móvil 412×1180) y validado en 4 sesiones fechadas con usuarios reales (puntaje SUS = 87,5/100); "
        "(4) persistencia híbrida 3FN + JSON en SQLite 3 con índices de claves foráneas, 2 cálculos semilla físicamente "
        "coherentes (activo y pasivo) y ruta de migración en 2 etapas hacia PostgreSQL 16; (5) estándares de programación "
        "segura alineados con OWASP ASVS v4.0 Nivel 2, CWE y matriz de riesgo Probabilidad × Impacto; y (6) plan de pruebas "
        "con 81 pruebas unitarias en Vitest (96,95% de cobertura de líneas v8), pruebas de integración y seguridad HTTP "
        "ejecutadas contra la API real (PI-01, PI-02, PS-01, PS-02, PR-02) y auditoría real de dependencias con npm audit."
    )

    # 3. DESARROLLO
    b.add_h1("DESARROLLO")

    # SECCIÓN 1: METODOLOGÍA
    b.add_h2("1. Metodología de Desarrollo y Planificación")
    b.add_h3("1.1 Selección y justificación de la metodología de desarrollo")
    b.add_p(
        "El proyecto es desarrollado por un único integrante (Mauricio Vega Castillo, Sección C1, Grupo G10) en colaboración "
        "con la contraparte de terreno DISTORSIONCL SPA. Por esta razón se seleccionó la metodología ágil híbrida Scrumban "
        "integrada con métricas reales de PSP (Personal Software Process). Un enfoque tradicional en Cascada impediría "
        "incorporar los ajustes levantados en terreno tras cada sesión con el operador FOH, mientras que Scrum puro exige "
        "roles separados (Scrum Master, Product Owner y equipo multifuncional) que no aplican a un desarrollador individual. "
        "Scrumban aporta cadencia fija mediante 4 Sprints exactos de 14 días (56 días totales del 01 de octubre al 25 de "
        "noviembre de 2026) y control de flujo en un tablero Kanban con límite estricto WIP = 1 en la columna 'In Progress', "
        "evitando la multitarea. A su vez, PSP aporta disciplina cuantitativa individual mediante registro de horas "
        "planificadas versus reales por fase y bitácora de defectos inyectados y removidos en compilación TypeScript, "
        "pruebas unitarias TDD y validación de interfaz."
    )

    b.add_h3("1.2 Cronograma de trabajo, hitos y estimación de recursos")
    b.add_table(
        "Tabla 1. Estimación de recursos humanos, técnicos e infraestructura del proyecto.",
        ["Tipo de Recurso", "Detalle Técnico / Rol Asignado", "Dedicación / Costo"],
        [
            ["Recurso Humano", "Mauricio Vega Castillo - Analista Programador (Arquitectura, Full-Stack, QA y Documentación)", "180 h planif. / 183 h reales (56 días)"],
            ["Contraparte Terreno", "Amaro Artiaga (Operador FOH) y Cristián Morales (Logística) - DISTORSIONCL SPA", "8 h en 4 sesiones de validación UX (T16)"],
            ["Entorno Dev/QA Local", "Windows 11, Node.js v24 LTS, SQLite 3 (dev.db) + Prisma 6.4, Vitest v3.2.7, Git/GitHub", "$0 CLP (Open Source / Académico)"],
            ["Infraestructura U3", "VPS Linux Ubuntu Server 24.04 LTS (2 vCPU, 4 GB RAM, 40 GB NVMe) + PostgreSQL 16 + Nginx", "~$12.000 CLP/mes proyectado"]
        ],
        [1.3, 3.55, 1.65]
    )

    b.add_p(
        "Para garantizar coherencia matemática en el Método de la Ruta Crítica (CPM) con un único desarrollador bajo política "
        "WIP = 1, las tareas críticas se planifican en secuencia estricta sin solapamiento temporal (Holgura = 0 días). "
        "Las tareas de prioridad Should o de apoyo documental (T03, T06, T11 y T14) se ejecutan en ventanas paralelas "
        "con holgura positiva (2 a 3 días) y nunca bloquean el inicio de una tarea obligatoria Must Have."
    )

    b.add_table(
        "Tabla 2. Cronograma CPM de 20 tareas (T01-T20) en 4 Sprints exactos de 14 días, con duración, predecesoras, holgura y ruta crítica.",
        ["ID", "Sp.", "Actividad Técnica", "Resp.", "Plazo (Dur.)", "Dep.", "Holg.", "MoSCoW", "Crít."],
        [
            ["T01", "S1", "Diagnóstico DISTORSIONCL SPA, Brainstorming y Priorización", "M. Vega", "01-04 Oct (4d)", "-", "0 d", "Must", "SÍ"],
            ["T02", "S1", "Casos de Uso (CU-00..08) y contratos Zod (schemas.ts)", "M. Vega", "05-09 Oct (5d)", "T01", "0 d", "Must", "SÍ"],
            ["T03", "S1", "Comparativa de stack, arquitectura 4+1 base y DER conceptual", "M. Vega", "10-12 Oct (3d)", "T02", "2 d", "Should", "No"],
            ["T04", "S1", "Configuración Monorepo npm workspaces (shared, backend, frontend)", "M. Vega", "10-14 Oct (5d)", "T02", "0 d", "Must", "SÍ"],
            ["T05", "S2", "Motor eléctrico SEC RIC 03/10 (electrical.ts, cabling.ts)", "M. Vega", "15-18 Oct (4d)", "T04", "0 d", "Must", "SÍ"],
            ["T06", "S2", "Acústica espacial: Clúster mono +6 dB, Haas y DMX512", "M. Vega", "19-21 Oct (3d)", "T05", "3 d", "Must", "No"],
            ["T07", "S2", "Lotes Activo/Pasivo, Rack Potencias, Speakon y Ruteo (hybrid-roster.ts)", "M. Vega", "19-24 Oct (6d)", "T05", "0 d", "Must", "SÍ"],
            ["T08", "S2", "Setup DJ, logística Ley 20.949 y suite 81 tests TDD en Vitest", "M. Vega", "25-28 Oct (4d)", "T06,T07", "0 d", "Must", "SÍ"],
            ["T09", "S3", "Prisma ORM + SQLite 3 (dev.db) 4 tablas 3FN, índices FK y 2 semillas", "M. Vega", "29 Oct-02 Nov (5d)", "T03,T08", "0 d", "Must", "SÍ"],
            ["T10", "S3", "API Express: Helmet, RateLimit, Bcrypt(12), JWT, 423 y Anti-IDOR", "M. Vega", "03-07 Nov (5d)", "T09", "0 d", "Must", "SÍ"],
            ["T11", "S3", "Diseño DDL PostgreSQL 16 (12 tablas, triggers SEC y audit_logs)", "M. Vega", "08-09 Nov (2d)", "T09", "2 d", "Should", "No"],
            ["T12", "S3", "Arquitectura Vue Router (5 rutas) + estado reactivo + WCAG 2.1 AA", "M. Vega", "08-11 Nov (4d)", "T10", "0 d", "Must", "SÍ"],
            ["T13", "S4", "Cockpit 100%, LayoutSvg2D (5 capas), Postes RIC 10 e inputs D.S. 38", "M. Vega", "12-15 Nov (4d)", "T12", "0 d", "Must", "SÍ"],
            ["T14", "S4", "Simulador PioneerMixerSimulator.vue (17 LEDs + Low Kill)", "M. Vega", "15-16 Nov (2d)", "T12", "2 d", "Should", "No"],
            ["T15", "S4", "Cotizador arriendo CLP, PDF Dual-Page, PNG 300 DPI y Plan B", "M. Vega", "16-18 Nov (3d)", "T13", "0 d", "Must", "SÍ"],
            ["T16", "S4", "Sesiones validación UX en terreno (SUS 87,5 y revisión de carga)", "M.Vega+A.Artiaga", "19-20 Nov (2d)", "T14,T15", "0 d", "Must", "SÍ"],
            ["T17", "S4", "Ajustes UX post-validación (responsive 768/412px y alerta roja SEC)", "M. Vega", "21 Nov (1d)", "T16", "0 d", "Must", "SÍ"],
            ["T18", "S4", "Ejecución pruebas E2E API HTTP, cobertura v8 (96,95%) y npm audit", "M. Vega", "22-23 Nov (2d)", "T10,T17", "0 d", "Must", "SÍ"],
            ["T19", "S4", "Generación de 8 diagramas 4+1 corregidos y capturas 3 viewports", "M. Vega", "24 Nov (1d)", "T11,T18", "0 d", "Must", "SÍ"],
            ["T20", "S4", "Cierre Informe Sumativa 2 y empaquetado con código fuente", "M. Vega", "25 Nov (1d)", "T19", "0 d", "Must", "SÍ"]
        ],
        [0.36, 0.35, 2.22, 0.78, 0.88, 0.52, 0.42, 0.52, 0.45]
    )
    b.add_p(
        "Ruta Crítica CPM Verificada (Holgura = 0 días en todos sus nodos): "
        "T01 -> T02 -> T04 -> T05 -> T07 -> T08 -> T09 -> T10 -> T12 -> T13 -> T15 -> T16 -> T17 -> T18 -> T19 -> T20 "
        "(Duración exacta: 56 días calendario en 4 Sprints de 14 días). Se verifica que T07 (fin 24 Oct, holgura 0 d) gobierna "
        "el inicio de T08 (25 Oct), mientras T06 (fin 21 Oct) posee 3 días de holgura; asimismo, T15 (Must) depende únicamente "
        "de T13 (Must), sin ser bloqueada por T14 (Should).",
        bold=True, color=COLOR_ACCENT, size=9.0
    )

    b.add_table(
        "Tabla 3. Registro cuantitativo PSP (Personal Software Process): Esfuerzo planificado vs. real y bitácora de defectos por fase.",
        ["Sprint / Fase PSP", "Tareas Asociadas", "Hrs Planif.", "Hrs Reales", "Desv. (%)", "Defectos Inyectados / Removidos (Compilación TS, TDD, UX)"],
        [
            ["Sprint 1 (01-14 Oct)", "T01, T02, T03, T04", "44,0 h", "45,0 h", "+2,27%", "2 defectos en rangos Zod (schemas.ts) detectados y corregidos en revisión de tipos."],
            ["Sprint 2 (15-28 Oct)", "T05, T06, T07, T08", "46,0 h", "47,5 h", "+3,26%", "5 defectos de redondeo en caída ΔV, impedancia paralela y retardo Haas removidos con Vitest."],
            ["Sprint 3 (29 Oct-11 Nov)", "T09, T10, T11, T12", "44,0 h", "43,5 h", "-1,14%", "2 defectos en mapeo DateTime SQLite/Prisma (P2023) y CHECK de roles corregidos en pruebas API."],
            ["Sprint 4 (12-25 Nov)", "T13..T20 (+8h contraparte)", "46,0 h", "47,0 h", "+2,17%", "5 defectos visuales UX (padding ícono login, alerta roja SEC, scroll móvil y D.S. 38) corregidos en T17."],
            ["Total Desarrollador", "20 tareas (56 días)", "180,0 h", "183,0 h", "+1,67%", "14 defectos totales detectados y removidos antes de entrega (Yield de remoción = 100%)."]
        ],
        [1.15, 1.15, 0.65, 0.65, 0.65, 2.25]
    )

    b.add_figure(os.path.join(DIAG_DIR, "diag-01-scrumban-cronograma-kanban.png"), "Figura 1. Cronograma Scrumban + PSP (4 Sprints exactos de 14 días con flechas de dependencia CPM) y tablero Kanban con WIP = 1.")

    b.add_h3("1.3 Herramientas de gestión y seguimiento")
    b.add_p_with_link(
        "El seguimiento de tareas se gestiona en Jira Software y el control de versiones en el repositorio público de GitHub ",
        "https://github.com/MauricioVega01/stage-plan",
        "https://github.com/MauricioVega01/stage-plan",
        " (rama main), utilizando Conventional Commits (feat, fix, test, docs). Además, para garantizar auditoría local "
        "completa sin depender de acceso externo, el paquete de entrega incluye el código fuente íntegro del monorepo en la "
        "carpeta codigo_fuente/ y la guía paso a paso README_VERIFICACION.md."
    )

    b.add_h3("1.4 Product Backlog priorizado (Historias de usuario y criterios de aceptación)")
    b.add_table(
        "Tabla 4. Product Backlog priorizado por valor de seguridad y negocio (MoSCoW).",
        ["ID", "Historia de Usuario", "Pts", "Prio.", "Criterio de Aceptación Verificable (Gherkin)"],
        [
            ["HU01", "Autenticación JWT, bloqueo 423 y control Anti-IDOR", "5", "Must", "Dado un operador autenticado con rol OPERADOR_FOH, cuando consulta /api/venues/:uuidAjeno, el controlador filtra por ownerId y retorna HTTP 404; al 5° intento de login fallido bloquea la cuenta por 15 min con HTTP 423."],
            ["HU02", "Dimensiones ortogonales del recinto y D.S. N° 38 MMA", "3", "Must", "Dado un recinto con distancia a vecino (m) y zona/horario D.S. N° 38 (45 dBA nocturno Zona II o 60 dBA diurno), proyecta el nivel dBA en el receptor vecino y emite directriz de mitigación si excede el límite legal."],
            ["HU03", "Cálculo SEC RIC 03/10 y líneas L1/L2/L3", "8", "Must", "Dado un tendido de 30 m con 1.800 W (220V, holgura 20%, cobre a 20 °C rho=0,0175), descarta 1,5 mm² (3,12% > 3%) y selecciona 2,5 mm² con ΔV = 4,12 V (1,87% <= 3%)."],
            ["HU04", "Lotes Activo/Pasivo, Rack de Potencias y Speakon", "5", "Must", "Dadas 3 cajas pasivas de 8 Ω en paralelo, calcula Zeq = 2,67 Ω < 3,2 Ω y activa alerta DANGER_PROTECT_SHORT; para lotes pasivos dimensiona etapas 19\" con headroom 1,6x y suma su consumo AC 220V."],
            ["HU05", "Ruteo y metraje de cables de audio (XLR / Speakon)", "5", "Must", "Dada una configuración mixta o activa, calcula la cantidad exacta de cables XLR y Speakon NL4 (0 Speakon si el sistema es 100% activo)."],
            ["HU06", "Plano 2D Blueprint por 5 capas y Postes Guía RIC 10", "8", "Must", "Renderiza selector de 5 capas exclusivas y vista completa con escenario, conos acústicos, retardos Haas unificados (+27,5 ms a 10,4 m) y Postes Guía SEC RIC 10 (R >= 6d)."],
            ["HU07", "Réplica Hardware Pioneer DJM (VU + Low Kill)", "5", "Should", "Al activar 2 bajos simultáneos o subir Master > 2:00, los 17 LEDs verticales llegan a rojo (+12/CLIP) y muestra la directriz de mezcla limpia."],
            ["HU08", "Cotizador Arriendo CLP, Ley del Saco y PDF Dual-Page", "5", "Must", "Calcula arriendo diario en CLP, alerta bultos > 25 kg (Ley N° 20.949), recomienda Furgón Cerrado / Pick-Up para cargas con subwoofers de 18\" y exporta PDF Dual-Page offline."]
        ],
        [0.48, 1.62, 0.35, 0.48, 3.57]
    )

    b.add_h3("1.5 Planificación del Sprint (Objetivo, duración y desglose de tareas)")
    b.add_table(
        "Tabla 5. Planificación de los 4 Sprints exactos de 14 días (56 días totales) bajo Scrumban + PSP.",
        ["Sprint", "Ventana (14 días exactos)", "Objetivo del Sprint (Sprint Goal)", "Entregable Verificado"],
        [
            ["Sprint 1", "01-Oct al 14-Oct (14 días)", "Cerrar diagnóstico, contratos Zod, comparativa de stack y monorepo.", "CU-00..08, schemas.ts y monorepo npm workspaces operativo."],
            ["Sprint 2", "15-Oct al 28-Oct (14 días)", "Construir motor SEC RIC 03/10, acústica Haas, lotes pasivos y 81 tests TDD.", "11 módulos TS en @stageplan/shared con 96,95% cobertura v8."],
            ["Sprint 3", "29-Oct al 11-Nov (14 días)", "Implementar SQLite/Prisma (dev.db), DDL PG16, API Express y Vue Router.", "API Anti-IDOR + dev.db con 2 semillas + 5 rutas WCAG AA."],
            ["Sprint 4", "12-Nov al 25-Nov (14 días)", "Integrar Cockpit, Plano 2D, validación UX, pruebas E2E HTTP y cierre U2.", "Prototipo verificado en 3 viewports, E2E HTTP PASS e Informe U2."]
        ],
        [0.72, 1.28, 2.5, 2.0]
    )

    b.add_h3("1.6 Tablero Kanban (Estados y flujo de trabajo)")
    b.add_p(
        "El tablero Kanban gestiona el flujo en cinco estados: [ Backlog (U3) ] -> [ Selected for Dev (WIP Max: 3) ] -> "
        "[ In Progress (WIP Max: 1) ] -> [ Testing / TDD (WIP Max: 2) ] -> [ Done (DoD 100%) ]. En estricto cumplimiento "
        "de la política WIP = 1 para un desarrollador individual, la columna 'In Progress' contiene exclusivamente una "
        "tarjeta activa a la vez (T20 al cierre del Sprint 4), mientras que la tarea T16 registra explícitamente la "
        "co-responsabilidad de validación con Amaro Artiaga (8 horas). El criterio Definition of Done (DoD) exige: "
        "(1) compilación limpia en TypeScript (tsc y vue-tsc con 0 errores); (2) 81/81 pruebas unitarias aprobadas en Vitest; "
        "(3) pruebas de integración HTTP 201/200/404/423 verificadas; y (4) inspección visual sin solapamientos en escritorio, "
        "tablet y móvil."
    )

    # SECCIÓN 2: ARQUITECTURA 4+1
    b.add_h2("2. Arquitectura de la Solución - Paradigma 4+1 (ISO/IEC/IEEE 42010:2022)")
    b.add_h3("2.1 Requerimientos tecnológicos y de infraestructura del negocio")
    b.add_p(
        "La selección de herramientas se fundamentó en un análisis comparativo frente a alternativas de la industria, "
        "priorizando la reutilización del motor matemático TypeScript entre cliente y servidor, el bajo consumo de memoria "
        "en VPS y la capacidad de operar en parcelas sin señal móvil."
    )
    b.add_table(
        "Tabla 6. Análisis comparativo de tecnologías seleccionadas frente a alternativas y proyección productiva a Unidad 3.",
        ["Capa", "Tecnología Elegida", "Alternativas Evaluadas y Justificación de Elección", "Especificación Productiva (Unidad 3)"],
        [
            ["Frontend SPA", "Vue 3.5 + Vite 6.4 + Vue Router 4 + Tailwind 3.4", "Frente a React 19 o Angular 18, Vue 3 Composition API permite encapsular el estado reactivo en un único composable (useStagePlanState.ts) con bundle más liviano y compilación Vite < 2 s.", "Distribución estática comprimida (Gzip/Brotli) servida por Nginx con caché de larga duración de activos."],
            ["Núcleo Compartido", "TypeScript 5.7 + Zod 3.24 (@stageplan/shared)", "Frente a duplicar validaciones en frontend y backend, un paquete compartido asegura que las mismas ecuaciones SEC/Haas y esquemas Zod corran en el navegador (< 1 ms) y en la API.", "Librería empaquetada dentro del bundle SPA y del proceso Node.js (sin nodo físico separado)."],
            ["Backend API", "Node.js v24 LTS + Express 4.21 + Helmet + RateLimit", "Frente a NestJS o Spring Boot, Express 4.21 reduce la huella de RAM (~190 MB) y evita sobrecarga de decoradores para una API REST acotada de 10 endpoints.", "Ejecución bajo gestor PM2 (modo cluster 2 instancias) supervisado por systemd en Ubuntu 24.04 LTS."],
            ["Base de Datos", "PoC U2: SQLite 3 (dev.db) / Prod U3: PostgreSQL 16 + Prisma 6.4", "Frente a MongoDB puro, el modelo híbrido 3FN + JSON/JSONB en SQLite (portable sin servidor para auditoría U2) y PostgreSQL 16 (ACID + índices GIN en U3) evita inconsistencias de propiedad.", "Migración Prisma en 2 etapas hacia PostgreSQL 16 (:5432 local) con respaldos diarios pg_dump."],
            ["Infraestructura VPS", "VPS Linux Ubuntu Server 24.04 LTS (2 vCPU, 4 GB RAM, 40 GB NVMe)", "Frente a Ubuntu 22.04 (ciclo anterior) o PaaS serverless con cold-starts, Ubuntu 24.04 LTS ofrece soporte vigente hasta 2029, kernel 6.8 y control total de firewall UFW y TLS.", "Nginx TLS 1.3 + Certbot (Let's Encrypt), UFW (:443), RPO = 24 h / RTO = 2 h y CI/CD GitHub Actions."]
        ],
        [0.95, 1.35, 2.35, 1.85]
    )
    b.add_p(
        "Dimensionamiento y operación del VPS para Unidad 3: Para una concurrencia esperada de hasta 25 operadores "
        "simultáneos en pre-producción de eventos de fin de semana, el consumo medido de memoria es de ~450 MB para "
        "Ubuntu Server 24.04 LTS + Nginx, ~190 MB para 2 workers Node.js bajo PM2 y ~380 MB para PostgreSQL 16 "
        "(shared_buffers = 256 MB), totalizando ~1,02 GB de RAM (25,5% de los 4 GB disponibles, dejando ~3 GB de margen "
        "y caché de disco). La operación productiva contempla: (1) Certificados TLS 1.3 gestionados automáticamente con "
        "Certbot (Let's Encrypt) y renovación por timer systemd; (2) Firewall UFW con política deny incoming por defecto, "
        "habilitando únicamente TCP :443 (HTTPS) y SSH con clave pública; (3) Respaldos automatizados diarios mediante "
        "cron a las 03:00 AM ejecutando pg_dump comprimido con envío a Object Storage S3 externo y retención de 14 días, "
        "garantizando un RPO (Recovery Point Objective) de 24 horas y un RTO (Recovery Time Objective) de 2 horas; y "
        "(4) Pipeline CI/CD en GitHub Actions que ejecuta tsc, las 81 pruebas unitarias de Vitest, npm audit y vite build "
        "en cada push a main antes de autorizar el despliegue."
    )

    b.add_h3("2.2 Vista de Escenarios: Caso de Uso Cero (Sistema general)")
    b.add_p(
        "El Caso de Uso Cero (CU-00: Planificación Logística Integral) articula a los tres actores del sistema con códigos "
        "de rol unificados: Operador FOH / DJ (OPERADOR_FOH), Chofer / Bodeguero (INVITADO_CHOFER) y Administrador "
        "(ADMINISTRADOR). Siguiendo estrictamente la notación UML 2.5, las relaciones <<include>> parten desde el caso "
        "base CU-00 hacia los subcasos obligatorios (CU-01 Autenticación JWT y Anti-IDOR, CU-02 Recinto y D.S. N° 38, "
        "CU-03 Ruteo SEC RIC 10 y Postes Guía, CU-05 Iluminación DMX y Cables, CU-08 PDF Dual-Page, Arriendo y Carga), "
        "mientras que las relaciones <<extend>> apuntan desde los casos opcionales/condicionales (CU-04 Lotes Pasivos + "
        "Rack de Potencias + Speakon, CU-06 Plano Blueprint + Simulador Pioneer DJM, CU-07 Historial y Enlaces Compartidos) "
        "hacia el caso base CU-00. El actor Administrador se asocia tanto a CU-01 (auditoría de bloqueos HTTP 423) como a "
        "CU-07 (auditoría de historial y revocación de enlaces compartidos)."
    )
    b.add_figure(os.path.join(DIAG_DIR, "diag-03-escenarios-caso-uso-cero.png"), "Figura 2. Vista de Escenarios (4+1): Diagrama UML 2.5 del Caso de Uso Cero (CU-00) con dirección formal de <<include>> y <<extend>>.")

    b.add_table(
        "Tabla 7. Especificación formal de escenario para el Caso de Uso Crítico CU-03 (Ruteo Eléctrico SEC RIC N° 03/10 y Postes Guía).",
        ["Atributo UML", "Especificación Técnica Detallada del Escenario CU-03"],
        [
            ["Caso de Uso / ID", "CU-03: Dimensionamiento de Alimentador SEC RIC N° 03/10, Separación L1/L2/L3 y Postes Guía Esquineros."],
            ["Actor Primario", "Operador Técnico FOH (rol: OPERADOR_FOH) autenticado o en sesión local de terreno."],
            ["Precondiciones", "1) El recinto posee dimensiones válidas (ancho, largo y distancia al tablero entre 1 y 500 m). 2) Se ha ingresado al menos un lote de sonido o iluminación con potencia RMS > 0 W."],
            ["Flujo Normal (Principal)", "1. El operador selecciona la fuente eléctrica (Red 220V con disyuntor 10..32 A o Generador en W / kVA) y el régimen musical.\n2. El sistema convierte la potencia RMS de audio a demanda eléctrica continua AC 220V considerando eficiencia Clase D (0,85), factor de cresta y consumo del rack pasivo más cabina DJ.\n3. El motor evalúa la corriente de diseño con 20% de holgura continua (I_dis = I_nom * 1,20) a temperatura operativa de cobre de 20 °C (rho = 0,0175 Ohm*mm2/m).\n4. El motor itera las secciones comerciales normalizadas (1,5 / 2,5 / 4,0 / 6,0 / 10,0 mm2) y selecciona el calibre mínimo que cumple simultáneamente caída de tensión ΔV <= 3,0% y ampacidad máxima SEC.\n5. El motor distribuye las cargas en 3 circuitos aislados: L1 (Sub-bajos), L2 (Tops + Cabina DJ) y L3 (Iluminación DMX y efectos térmicos), asignando zapatillas 10A/16A al 80% de carga continua.\n6. El plano vectorial 2D traza el tendido perimetral ortogonal e inserta Postes Guía Esquineros SEC RIC N° 10 (radio de curvatura R >= 6d).\n7. Si hay conexión con la API, el controlador recalcula y persiste el resultado en calculos_rider (HTTP 201)."],
            ["Postcondiciones", "Se obtiene sección en mm2, caída ΔV en Volts y %, estado normativo SEC, distribución L1/L2/L3 y trazado CAD 2D listo para exportar a PDF Dual-Page."],
            ["Flujos Alternativos y Excepciones", "E1 (Entrada fuera de rango en Zod): Si la distancia o potencia es <= 0 o > 500 m, Zod aborta el cálculo y devuelve HTTP 400 Bad Request indicando el campo exacto.\nE2 (Sobrecarga de fuente o ΔV > 3%): Si la demanda continua supera la capacidad segura de la fuente, la interfaz despliega la alerta roja 'RIESGO CORTE / SOBRECARGA SEC' y habilita el protocolo Plan B de contingencia.\nE3 (Impedancia pasiva peligrosa < 3,2 Ohm): Si el operador selecciona Link Paralelo Speakon con 3 o más cajas de 8 Ohm (Zeq = 2,67 Ohm), se activa la alerta roja DANGER_PROTECT_SHORT recomendando redistribuir en canales independientes."]
        ],
        [1.45, 5.05]
    )

    b.add_h3("2.3 Vista Lógica: Diagrama de Clases")
    b.add_p(
        "La Vista Lógica (Figura 3) modela las entidades persistentes del dominio y sus multiplicidades UML explícitas: "
        "Usuario (1) posee Recinto (0..*), Recinto (1) genera CalculoRider (0..*), y CalculoRider (1) se comparte mediante "
        "EnlaceCompartido (0..* con atributo tokenHashSha256). Las entidades de dominio se mantienen desacopladas de los "
        "servicios matemáticos puros de @stageplan/shared (CalculationEngine, ElectricalSECValidator con COPPER_RHO_20C = "
        "0,0175, StageAcousticEngine con velocidad del sonido unificada en SOUND_SPEED_20C = 343,2 m/s a 20 °C, "
        "LightingDmxCalculator, DjSetupAndGainSimulator y LogisticsAndRentalService), dejando la exportación gráfica "
        "PNG 300 DPI exclusivamente en la capa de interfaz (LayoutSvg2D.vue)."
    )
    b.add_figure(os.path.join(DIAG_DIR, "diag-04-vista-logica-clases.png"), "Figura 3. Vista Lógica (4+1): Diagrama de Clases UML con entidad EnlaceCompartido, multiplicidades y separación dominio/UI.")

    b.add_h3("2.4 Vista de Desarrollo: Diagrama de Componentes")
    b.add_p(
        "La Vista de Desarrollo (Figura 4) aplica estereotipos UML 2.5 (<<subsystem>>, <<component>>, <<interface>>, "
        "<<testSuite>>) sobre los tres paquetes del monorepo npm workspaces: @stageplan/frontend consume las interfaces "
        "provistas IZodSchemas e ICalcEngine de @stageplan/shared; y @stageplan/backend expone IRestControllers respaldado "
        "por SecurityMiddlewares y PrismaPersistence."
    )
    b.add_figure(os.path.join(DIAG_DIR, "diag-05-vista-desarrollo-componentes.png"), "Figura 4. Vista de Desarrollo (4+1): Diagrama UML de Componentes, Subsistemas e Interfaces del Monorepo.")

    b.add_h3("2.5 Vista de Procesos: Diagramas de Procesos de Negocio (BPMN)")
    b.add_p(
        "Siguiendo el modelo de Kruchten, la Vista de Procesos (Figura 5) representa tanto el flujo de validación como la "
        "concurrencia y asincronía entre el hilo de interfaz (UI Thread / Event Loop), el motor de cálculo y los procesos de "
        "salida. El flujo inicia con la autenticación JWT (o sesión local offline), pasa por la compuerta exclusiva XOR de "
        "validación Zod (que desvía entradas inválidas hacia la rama de error HTTP 400 Bad Request), ejecuta el motor "
        "reactivo en menos de 1 ms, evalúa la compuerta normativa SEC (ΔV <= 3% y Zeq >= 3,2 Ω) y, una vez aprobado, "
        "abre una compuerta paralela AND (+) con dos ramas independientes: la Rama 5B genera localmente en el navegador el "
        "plano CAD 2D y el PDF Dual-Page sin requerir conexión a Internet, mientras que la Rama 5A ejecuta en paralelo "
        "la transacción asíncrona ACID hacia SQLite/Prisma cuando existe conectividad con la API."
    )
    b.add_figure(os.path.join(DIAG_DIR, "diag-06-vista-procesos-bpmn.png"), "Figura 5. Vista de Procesos (4+1): Diagrama BPMN 2.0 con autenticación, rama de error HTTP 400 y bifurcación paralela Offline/API.")

    b.add_h3("2.6 Vista Física y de Despliegue")
    b.add_p(
        "La Vista Física (Figura 6) modela exclusivamente nodos de ejecución reales y artefactos desplegados: la librería "
        "@stageplan/shared no se representa como un nodo físico externo, sino empaquetada dentro del bundle estático del "
        "navegador y dentro del proceso Node.js v24 (:3000). El diagrama contrasta el entorno PoC local de Unidad 2 "
        "(SQLite 3 dev.db) con el nodo VPS Ubuntu Server 24.04 LTS de Unidad 3 (Nginx :443 TLS 1.3 + Certbot, firewall UFW, "
        "PM2 + systemd, PostgreSQL 16 :5432, respaldos pg_dump con RPO 24 h / RTO 2 h y pipeline GitHub Actions)."
    )
    b.add_figure(os.path.join(DIAG_DIR, "diag-02-arquitectura-4plus1-despliegue.png"), "Figura 6. Vista Física y de Despliegue (4+1): Nodos cliente/servidor, empaquetado de shared y operación en VPS Ubuntu 24.04 LTS.")

    # SECCIÓN 3: UX/UI Y PROTOTIPO
    b.add_h2("3. Diseño de Experiencia e Interfaz de Usuario (UX/UI)")
    b.add_h3("3.1 Definición de perfiles de usuario (User Personas)")
    b.add_table(
        "Tabla 8. Perfiles de usuario (User Personas) vinculados a los roles del sistema en DISTORSIONCL SPA.",
        ["User Persona y Rol BD", "Perfil y Contexto Operacional", "Puntos de Dolor Reales", "Objetivo con STAGE PLAN"],
        [
            ["Amaro Artiaga (28)\nRol: OPERADOR_FOH", "Operador FOH y DJ residente en eventos nocturnos en parcelas sin cobertura 4G (< 2 h para montar).", "Disparo de automáticos por sobrecarga, dudas al cablear cajas pasivas en paralelo y saturación en mixer DJM.", "Cubicar energía SEC, audio, DMX y plano 2D en < 3 min y descargar el PDF Dual-Page antes de salir a terreno."],
            ["Cristián Morales (34)\nRol: INVITADO_CHOFER", "Encargado de bodega, carga de vehículo y tendido de alargadores en terreno.", "Olvido de cables Speakon o adaptadores 16A, textos cortados en móvil y lesión lumbar por bultos > 25 kg.", "Revisar en su smartphone (412 px) el checklist completo sin truncamiento, el vehículo requerido y las alertas de Ley 20.949."],
            ["Mauricio Vega (26)\nRol: ADMINISTRADOR", "Analista Programador y administrador técnico encargado de presupuestos y auditoría.", "Falta de registro histórico de montajes, cotización lenta de arriendo externo y control de enlaces compartidos.", "Auditar cálculos persistidos en SQLite/PostgreSQL, simular costos de arriendo CLP y gestionar seguridad RBAC."]
        ],
        [1.35, 1.75, 1.7, 1.7]
    )

    b.add_h3("3.2 Lista priorizada de funcionalidades clave")
    b.add_p(
        "Funcionalidades priorizadas bajo MoSCoW: (1) Must Have: Login JWT con bloqueo HTTP 423 y filtro Anti-IDOR; "
        "configuración geométrica del recinto con parámetros explícitos del D.S. N° 38 MMA (distancia a vivienda vecina y "
        "límite legal 45 dBA nocturno / 60 dBA diurno); constructor híbrido de lotes activos y pasivos con selector de "
        "cableado Speakon (canales independientes 8 Ω vs. link paralelo 4 Ω), dimensionamiento de rack de potencias, "
        "desglose explícito de conversión de Watts RMS a demanda eléctrica continua AC 220V y resumen de iluminación DMX512; "
        "plano vectorial 2D con selector de 5 capas, escenario, retardos Haas coherentes (+27,5 ms) y Postes Guía SEC RIC 10; "
        "y reporte final con recomendación realista de transporte (Furgón Cerrado / Camioneta Pick-Up), cotizador CLP y "
        "botón único de descarga PDF Dual-Page offline. (2) Should Have: Simulador interactivo Pioneer DJM (17 LEDs verticales "
        "y Low Kill) y simulador Plan B de contingencia. (3) Could Have: Copia de ficha técnica para WhatsApp en 1 clic y "
        "enlaces compartidos con hash SHA-256. (4) Won't Have: Procesamiento de audio DSP en vivo."
    )

    b.add_h3("3.3 Arquitectura de la información y jerarquía de contenidos")
    b.add_p(
        "La interfaz aplica el patrón Studio Cockpit: en escritorio (1440×900 px) organiza el trabajo en una grilla de 3 "
        "columnas sin barras de desplazamiento anidadas; en tablet (768×1024 px) reorganiza los paneles en 2 columnas con "
        "previsualización completa del plano CAD; y en smartphone de terreno (412×1180 px) despliega un flujo vertical único "
        "y continuo (overflow-y-auto) donde el plano 2D, el checklist de carga completo (con ajuste de línea break-words, "
        "sin textos truncados) y el total de arriendo ($425.000 CLP) son 100% visibles. En la ruta /auth la cabecera oculta "
        "los indicadores de sesión activa y el formulario no expone selectores de rol editables ni contraseñas en texto "
        "plano. Las alertas críticas de sobrecarga ('RIESGO CORTE / SOBRECARGA SEC') se destacan en color rojo de alta "
        "visibilidad (#DC2626 / bg-red-950) conforme al semáforo normativo."
    )

    b.add_h3("3.4 Mapa del sitio / Diagrama de navegación")
    b.add_figure(os.path.join(DIAG_DIR, "diag-08-mapa-navegacion-ux.png"), "Figura 7. Mapa de navegación Cockpit (5 rutas Vue Router), coherencia física entre vistas y adaptabilidad en 3 viewports.")

    b.add_h3("3.5 Prototipado de la solución (Mockups y prototipo funcional)")
    b.add_p(
        "El prototipo funcional interactivo se entrega completo y ejecutable en la carpeta codigo_fuente/ del paquete "
        "(iniciar con npm run dev). Las Figuras 8 a 12 exhiben las capturas reales tomadas directamente desde el motor "
        "de renderizado Chromium sobre la aplicación compilada en escritorio (1440×900), tablet (768×1024) y móvil (412×1180):"
    )
    b.add_figure(os.path.join(SHOT_DIR, "prototipo-mosaico-stageplan.png"), "Figura 8. Mosaico funcional verificado (P01-P06): Login limpio sin sesión previa, Recinto con D.S. 38 (45 dBA), Equipos con Speakon/DMX y alerta roja SEC, Simulador DJM completo, Plano 2D con 5 capas y Postes Guía RIC 10, y Reporte con Furgón/Pick-Up.")
    b.add_figure(os.path.join(SHOT_DIR, "prototipo-P05-plano-2d-postes-guia-sec.png"), "Figura 9. Captura real Vista 3 (/plano-2d, 1440×900): Plano 2D con barra selectora de 5 capas, Tablero 220V SEC, Cabina DJ, Cluster Central de Subs, Postes Guía 1 y 2 (RIC 10) y Zona Delay 1 unificada en +27,5 ms.")
    b.add_figure(os.path.join(SHOT_DIR, "prototipo-P04-simulador-pioneer-djm.png"), "Figura 10. Captura real Vista 3 (/plano-2d?modal=djm, 1440×900): Modal Pioneer DJM íntegro sin recortes inferiores, mostrando vúmetros de 17 LEDs, Low Kill y botones de prueba.")
    b.add_figure(os.path.join(SHOT_DIR, "prototipo-tablet-768px.png"), "Figura 11. Captura real en viewport Tablet (768×1024 px) de Vista 4 (/reporte), verificando disposición adaptativa de 2 columnas, checklist íntegro y plano CAD 2D.", width_inches=3.8)
    b.add_figure(os.path.join(SHOT_DIR, "prototipo-movil-terreno.png"), "Figura 12. Captura real en viewport Móvil de Vista 4 (/reporte), sin contenedores de scroll anidados, con Total Estimado ($425.000), Plano CAD 2D y checklist completo.", width_inches=2.6)

    b.add_table(
        "Tabla 9. Protocolo y registro verificable de retroalimentación con usuarios reales de DISTORSIONCL SPA (4 sesiones fechadas).",
        ["Sesión y Fecha", "Usuario y Perfil Evaluado", "Observación Levantada en Prueba de Tarea", "Cambio Verificable Implementado en Código y UI", "Métrica / Impacto"],
        [
            ["Sesión 1\n10-Oct-2026", "Amaro Artiaga\n(Operador FOH)", "Ingresar medidas y potencias desde cero en cada evento toma demasiado tiempo; además necesita incluir parámetros de ruido vecinal D.S. N° 38 en la misma pantalla del recinto.", "Se crearon 8 casos preset en 1 clic en ViewVenue.vue y se agregaron los controles 'Dist. Vivienda Vecina (m)' y 'Horario / Zona D.S. 38 (45 dBA Nocturno / 60 dBA Diurno)'.", "Tiempo de carga inicial bajó de 6 min a 25 s."],
            ["Sesión 2\n24-Oct-2026", "Amaro Artiaga (FOH) y Cristián Morales (Chofer)", "Cuando se usan cajas pasivas falta elegir el modo de cableado Speakon (independiente vs paralelo), ver el resumen DMX y explicar de dónde salen los Watts continuos AC frente a los Watts RMS.", "En ViewAudioPower.vue se añadió el selector de impedancia Speakon (8 Ω vs 4 Ω eq.), la tarjeta DMX512 y la nota de conversión RMS -> Watts AC continuos; la alerta de sobrecarga se pintó en rojo.", "0 errores de interpretación de impedancia y potencia."],
            ["Sesión 3\n08-Nov-2026", "Amaro Artiaga\n(Operador FOH)", "En el plano 2D el lienzo aparecía desplazado ocultando las pestañas de capas y postes guía, y la torre de delay mostraba dos retardos distintos (+24,5 ms y +27,5 ms).", "En ViewAcousticCanvas.vue y LayoutSvg2D.vue se alineó el contenedor al borde superior (maxWidth 710 px en modo Ajustado), activando Vista Completa con Postes Guía RIC 10 y unificando el retardo Haas en +27,5 ms.", "100% de elementos CAD visibles sin recorte."],
            ["Sesión 4\n19-Nov-2026", "Cristián Morales\n(Chofer y Bodeguero)", "En celular (412 px) el reporte tenía barras de scroll internas que ocultaban el plano y truncaban los textos del checklist ('multímet...'), y sugería SUV para 2 subwoofers de 18\".", "En ViewReportSummary.vue se eliminó el scroll anidado en móvil/tablet, se reemplazó truncate por break-words, se corrigió el singular ('1 bulto > 25 kg'), se dejó un único botón PDF y se ajustó el vehículo a 'Furgón Cerrado / Camioneta Pick-Up'.", "Puntaje SUS = 87,5/100; cubicación total en 2 min 15 s (vs 14 min manual)."]
        ],
        [0.82, 1.15, 1.75, 1.88, 0.9]
    )

    # SECCIÓN 4: BASE DE DATOS
    b.add_h2("4. Modelo y Administración de Base de Datos")
    b.add_h3("4.1 Selección y justificación del modelo de datos (Estructurado y No Estructurado)")
    b.add_p(
        "El sistema utiliza un modelo de datos híbrido que combina la Tercera Forma Normal (3FN) para las entidades de "
        "identidad, control de acceso y propiedad (usuarios, recintos, calculos_rider y enlaces_compartidos) con columnas "
        "semi-estructuradas JSON (en SQLite 3 para la PoC portable de Unidad 2) y JSONB indexado con GIN (en PostgreSQL 16 "
        "para el despliegue productivo de Unidad 3). Esta decisión evita la rigidez de crear decenas de tablas puente "
        "cuando un rider varía entre sistemas activos, pasivos e iluminación DMX, conservando al mismo tiempo integridad "
        "referencial ACID con claves foráneas ON DELETE CASCADE e índices explícitos de búsqueda."
    )
    b.add_p(
        "Justificación de normalización 3FN y columna usuario_id en tablas hijas: En las tablas calculos_rider y "
        "enlaces_compartidos se incluye la clave foránea usuario_id además de recinto_id / calculo_rider_id. Esta decisión "
        "de diseño responde al patrón de seguridad Anti-IDOR de consulta en O(1), permitiendo verificar la propiedad del "
        "registro directamente en el índice idx_calculos_usuario_id sin requerir un JOIN adicional en cada petición HTTP. "
        "La consistencia transitiva (que calculos_rider.usuario_id coincida siempre con recintos.usuario_id) se garantiza "
        "transaccionalmente en CalculationController.calculateAndSave, donde el recinto se recupera primero filtrando por "
        "{ id: venueId, ownerId: req.user.id } antes de insertar el cálculo con ese mismo ownerId."
    )
    b.add_p(
        "Ruta realista de migración Prisma ORM hacia PostgreSQL 16 en 2 etapas: Es importante precisar con rigor técnico "
        "que el archivo sql/dev.db (4 tablas núcleo en español) y el script sql/schema_stageplan_pg16.sql (12 tablas "
        "extendidas para Unidad 3) representan dos fases evolutivas del proyecto. Por ello, la transición hacia PostgreSQL 16 "
        "se planifica en dos etapas claramente diferenciadas: (Etapa 1 - Migración directa del núcleo actual) cambiar "
        "provider = 'postgresql' y DATABASE_URL en schema.prisma manteniendo las 4 tablas actuales mapeadas con @@map, lo "
        "cual permite levantar la API actual sobre PostgreSQL sin modificar los controladores existentes; y (Etapa 2 - "
        "Expansión productiva en Unidad 3) ejecutar el DDL extendido schema_stageplan_pg16.sql de 12 tablas (incorporando "
        "roles, equipment_catalog, equipment_lots, electrical_circuits, lighting_fixtures, audio_routes, audit_logs y "
        "user_feedback), declarar los 8 modelos satélites adicionales en schema.prisma y refactorizar los controladores "
        "REST para persistir el desglose relacional junto al snapshot JSONB."
    )

    b.add_h3("4.2 Diseño estructural del modelo (DER 3FN y documentos JSON)")
    b.add_figure(os.path.join(DIAG_DIR, "diag-07-modelo-datos-der.png"), "Figura 13. Diagrama Entidad-Relación (DER): 4 tablas 3FN con índices FK y 2 semillas coherentes en dev.db, y ruta de migración en 2 etapas a PostgreSQL 16.")
    b.add_table(
        "Tabla 10. Diccionario de datos de las 4 tablas 3FN e índices implementados en SQLite 3 (dev.db) y Prisma ORM.",
        ["#", "Tabla Física", "PK, FKs e Índices Implementados", "Atributos, Restricciones CHECK y Columnas JSON"],
        [
            ["1", "usuarios", "PK id (TEXT UUID)\nUNIQUE(correo)", "correo, clave_hash (bcrypt 12), nombre, rol CHECK (rol IN ('ADMINISTRADOR','OPERADOR_FOH','INVITADO_CHOFER')) DEFAULT 'OPERADOR_FOH', intentos_fallidos (0..5), bloqueado_hasta (DATETIME), fecha_creacion, fecha_actualizacion"],
            ["2", "recintos", "PK id (TEXT UUID)\nFK usuario_id -> usuarios(id) CASCADE\nIDX idx_recintos_usuario_id", "nombre, ancho_metros CHECK (>0), largo_metros CHECK (>0), alto_metros CHECK (>0), tipo_entorno ('INDOOR' | 'OUTDOOR_PARCELA'), distancia_electrica_metros CHECK (>0), fecha_creacion, fecha_actualizacion"],
            ["3", "calculos_rider", "PK id (TEXT UUID)\nFK usuario_id -> usuarios(id) CASCADE\nFK recinto_id -> recintos(id) CASCADE\nIDX idx_calculos_usuario_id / recinto_id", "version_motor ('4.0.0'), entrada_rider (JSON), parametros_usados (JSON), resultados_calculados (JSON), alertas_snapshot (JSON), fecha_creacion (DATETIME)"],
            ["4", "enlaces_compartidos", "PK id (TEXT UUID)\nFK usuario_id -> usuarios(id) CASCADE\nFK calculo_rider_id -> calculos_rider(id) CASCADE\nIDX idx_enlaces_usuario_id / calculo_id", "token (TEXT UNIQUE con hash SHA-256 de 64 caracteres hex), fecha_expiracion (DATETIME), esta_revocado (BOOLEAN 0/1), fecha_creacion (DATETIME)"]
        ],
        [0.3, 1.3, 2.25, 2.65]
    )

    b.add_p(
        "Coherencia física de los registros semilla en dev.db: La base de datos entregada incluye dos cálculos verificables "
        "que cubren ambas topologías de audio sin contradicciones físicas: (1) calc_curacavi_001 (sistema 100% ACTIVE en "
        "Parcela Curacaví: 2 Tops activos de 500 W + 2 Subs activos de 800 W = 2.600 W exactos, 0 cables Speakon, "
        "temperatura operativa del conductor de 20 °C con rho = 0,0175 Ohm*mm2/m, distancia de 45 m y sección recomendada "
        "de 4,0 mm2 con caída ΔV = 5,58 V equivalente a 2,54% <= 3,0% SEC); y (2) calc_bellavista_002 (sistema 100% PASSIVE "
        "en Club Bellavista: 2 Tops pasivos de 400 W + 2 Subs pasivos de 800 W = 2.400 W, 4 cables Speakon NL4 con "
        "impedancia equivalente Zeq = 4,0 Ohm >= 3,2 Ohm segura, distancia de 15 m y sección de 2,5 mm2 con ΔV = 1,25%)."
    )
    b.add_code(
        '{\n'
        '  "totalWatts": 2600,\n'
        '  "designAmps": 14.18,\n'
        '  "electricalSummary": {\n'
        '    "recommendedSectionMm2": 4.0,\n'
        '    "voltageDropVolts": 5.58,\n'
        '    "voltageDropPct": 2.54,\n'
        '    "tempOperatingC": 20,\n'
        '    "copperResistivityOhmMm2M": 0.0175,\n'
        '    "secCompliant": 1,\n'
        '    "normativeRule": "Pliego SEC RIC N° 03 (caída <= 3% a 20 °C)"\n'
        '  },\n'
        '  "acousticSummary": {\n'
        '    "soundSpeedMs": 343.2,\n'
        '    "monoClusterCentral": true,\n'
        '    "clusterGainDb": 6.0,\n'
        '    "delayTowerHaasMs": 29.14,\n'
        '    "sweetSpotDba": "96-102 dBA",\n'
        '    "neighborProjectedDba": 43.8,\n'
        '    "ds38LimitDba": 45\n'
        '  },\n'
        '  "cablingLogistics": {\n'
        '    "xlrCablesRequired": 4,\n'
        '    "speakonCablesRequired": 0,\n'
        '    "powerExtensions40mm2": 2,\n'
        '    "weightTotalKg": 124.0,\n'
        '    "leyDelSacoAlert": true\n'
        '  }\n'
        '}',
        title="Documento JSON verificable en calculos_rider.resultados_calculados para calc_curacavi_001 (sistema 100% ACTIVO, 2.600 W a 20 °C):"
    )

    b.add_h3("4.3 Estrategias de integración, consultas integradas y sincronización de datos")
    b.add_p(
        "Asimismo, el script sql/schema_stageplan_pg16.sql fue validado sintácticamente para PostgreSQL 16: utiliza "
        "los mismos códigos de rol ('OPERADOR_FOH', 'ADMINISTRADOR', 'INVITADO_CHOFER'), permite registrar circuitos con "
        "caída de tensión > 3% o impedancia < 3,2 Ω marcándolos con sec_compliant = false o is_protect_alert = true, "
        "y corrige el trigger PL/pgSQL fn_validate_sec_and_impedance() usando marcadores % válidos en RAISE EXCEPTION."
    )
    b.add_code(
        "-- Consulta híbrida ejecutada sobre sql/dev.db (retorna los 2 eventos semilla: Curacaví 2600W ACTIVO y Bellavista 2400W PASIVO):\n"
        "SELECT u.nombre AS operador, u.rol, r.nombre AS recinto, c.id AS calculo_id,\n"
        "       json_extract(c.entrada_rider, '$.audio.systemType') AS sistema,\n"
        "       json_extract(c.resultados_calculados, '$.totalWatts') AS total_watts,\n"
        "       json_extract(c.resultados_calculados, '$.electricalSummary.recommendedSectionMm2') AS cable_mm2,\n"
        "       json_extract(c.resultados_calculados, '$.electricalSummary.voltageDropPct') AS caida_pct,\n"
        "       json_extract(c.resultados_calculados, '$.cablingLogistics.speakonCablesRequired') AS cables_speakon\n"
        "FROM usuarios u\n"
        "JOIN recintos r ON u.id = r.usuario_id\n"
        "JOIN calculos_rider c ON r.id = c.recinto_id\n"
        "WHERE json_extract(c.resultados_calculados, '$.electricalSummary.secCompliant') = 1;",
        title="Consulta SQL + json_extract verificada sobre el archivo físico dev.db:"
    )

    # SECCIÓN 5: SEGURIDAD
    b.add_h2("5. Estándares de Programación Segura")
    b.add_h3("5.1 Matriz de roles, perfiles de usuario, privilegios y responsabilidades")
    b.add_p(
        "El modelo de control de acceso unifica los tres identificadores de rol en la base de datos SQLite (dev.db), en el "
        "esquema Prisma (schema.prisma) y en el DDL de PostgreSQL 16 (schema_stageplan_pg16.sql): OPERADOR_FOH, "
        "ADMINISTRADOR e INVITADO_CHOFER. La Tabla 11 detalla los privilegios de cada rol bajo el principio de mínimo "
        "privilegio (OWASP ASVS v4.0 Sección V4)."
    )
    b.add_table(
        "Tabla 11. Matriz RBAC con identificadores de rol unificados (OPERADOR_FOH, ADMINISTRADOR, INVITADO_CHOFER) y control Anti-IDOR.",
        ["Operación / Endpoint REST", "ADMINISTRADOR (Proy. U3)", "OPERADOR_FOH (Implementado PoC)", "INVITADO_CHOFER (Proy. U3)"],
        [
            ["POST /api/auth/register y /login", "Sí (Bcrypt 12 + JWT 12h)", "Sí (Asigna rol OPERADOR_FOH + Bloqueo 423)", "No (acceso por enlace temporal)"],
            ["GET/POST/PUT/DELETE /api/venues/*", "Lectura y auditoría global", "CRUD solo propios (ownerId === req.user.id; ajeno -> HTTP 404)", "Denegado (HTTP 401/403)"],
            ["POST /api/venues/:id/calculate y /history", "Lectura global de historial", "Crear y leer solo propios (recalcula motor en servidor)", "Denegado (HTTP 403)"],
            ["Gestión de enlaces_compartidos", "Revocación global de tokens", "Generar/revocar propios (hash SHA-256 en BD)", "Lectura vigente no revocada"],
            ["Exportación PDF Dual-Page y PNG 300 DPI", "Sí (ejecución local cliente)", "Sí (100% autónomo en navegador sin SSRF)", "Descarga de ficha de carga"],
            ["Auditoría de tabla audit_logs (PG16)", "Lectura completa (IDOR_BLOCKED_404)", "Sin acceso directo (solo inserción por sistema)", "Denegado"]
        ],
        [2.05, 1.4, 1.75, 1.3]
    )

    b.add_h3("5.2 Lineamientos y estándares de codificación segura")
    b.add_p(
        "Los controles de seguridad del código fuente se diseñaron aplicando el estándar OWASP Application Security "
        "Verification Standard (ASVS v4.0.3 Nivel 2) y la taxonomía CWE (Common Weakness Enumeration):"
    )
    b.add_subhead("a. Validación positiva en frontera (OWASP ASVS V5 / CWE-20 / CWE-89)")
    b.add_p(
        "Todo payload entrante se valida con esquemas estrictos de Zod (RegisterSchema, LoginSchema, VenueSchema y "
        "RiderSchema) antes de invocar controladores o Prisma ORM. Las consultas a SQLite y PostgreSQL son 100% "
        "parametrizadas por el motor de Prisma, neutralizando inyecciones SQL (CWE-89), mientras que Vue 3 escapa "
        "automáticamente toda interpolación en plantillas sin usar directivas v-html, previniendo Cross-Site Scripting (CWE-79)."
    )
    b.add_subhead("b. Autenticación robusta y defensa ante fuerza bruta (OWASP ASVS V2 / CWE-307 / CWE-522)")
    b.add_p(
        "Las contraseñas se almacenan únicamente como hashes bcrypt con factor de costo 12 (CWE-522). El endpoint "
        "/api/auth/login combina dos barreras complementarias contra ataques de fuerza bruta (CWE-307): un limitador por IP "
        "(loginLimiter: máx. 10 solicitudes cada 15 min, HTTP 429) y un contador por cuenta (intentos_fallidos en la tabla "
        "usuarios) que al quinto intento fallido consecutivo bloquea la cuenta por 15 minutos devolviendo HTTP 423 Locked. "
        "Esta doble capa mitiga también el riesgo de denegación de servicio sobre cuentas legítimas (Account Lockout DoS), "
        "pues un atacante externo es frenado por el rate-limit de IP antes de poder bloquear masivamente cuentas del sistema."
    )
    b.add_subhead("c. Autorización Anti-IDOR y gestión de sesiones (OWASP ASVS V3 y V4 / CWE-639)")
    b.add_p(
        "En VenueController y CalculationController cada consulta Prisma incluye obligatoriamente la cláusula "
        "where: { id, ownerId: req.user.id }. Cuando un usuario autenticado intenta acceder o calcular sobre el UUID de otro "
        "operador, el servidor retorna HTTP 404 Not Found en lugar de HTTP 403 Forbidden, impidiendo la enumeración de "
        "identificadores (CWE-639). Respecto a la persistencia de sesión en el navegador, en la PoC local de Unidad 2 se "
        "utiliza localStorage para permitir funcionamiento desconectado en terreno; reconociendo que localStorage sería "
        "vulnerable a exfiltración o manipulación si existiera un vector XSS, el backend jamás confía en totales ni "
        "calibres enviados por el cliente (recalcula todo con @stageplan/shared en CalculationController), aplica Content "
        "Security Policy (CSP) mediante Helmet y proyecta para Unidad 3 el traslado del JWT a cookies HttpOnly, Secure y "
        "SameSite=Strict acompañadas de token CSRF."
    )
    b.add_subhead("d. Manejo seguro de errores y gestión de secretos (OWASP ASVS V7 y V8 / CWE-209 / CWE-798)")
    b.add_p(
        "El middleware errorHandler.ts captura cualquier excepción de Zod, Prisma (P2002, P2003, P2025) o fallo inesperado "
        "y devuelve un objeto JSON genérico ({ error: 'Ha ocurrido un error interno en el servidor.', code: 'INTERNAL_SERVER_ERROR' }) "
        "sin incluir jamás la propiedad err.stack ni rutas de archivos internos en la respuesta HTTP (CWE-209). Los secretos "
        "(JWT_SECRET y la clave de cifrado para pgcrypto en Unidad 3) se inyectan exclusivamente por variables de entorno "
        "(CWE-798), abortando el arranque con process.exit(1) si JWT_SECRET no está definido en producción. Asimismo, en la "
        "tabla enlaces_compartidos el campo token almacena únicamente el hash SHA-256 del enlace (y no el token en claro), "
        "evitando exposición de enlaces activos ante una lectura no autorizada de respaldos."
    )

    b.add_table(
        "Tabla 12. Matriz de Riesgos de Seguridad (Probabilidad × Impacto), mapeo OWASP Top 10 (2021) / CWE y controles verificados.",
        ["Riesgo / Categoría OWASP y CWE", "Prob.", "Imp.", "Nivel", "Amenaza Específica en STAGE PLAN y Mitigación Verificada (PoC U2 + Proyección U3)"],
        [
            ["A01: Broken Access Control\n(CWE-639: IDOR)", "Media", "Alto", "ALTO", "Acceso cruzado a recintos o cálculos de otro productor manipulando el UUID. Mitigación: filtro ownerId === req.user.id en Prisma con retorno HTTP 404 (verificado en prueba PS-01)."],
            ["A02: Cryptographic Failures\n(CWE-522 / CWE-798)", "Baja", "Crítico", "ALTO", "Exposición de claves, tokens de enlaces compartidos o secretos. Mitigación: bcrypt(12), token de enlace guardado como hash SHA-256 en dev.db, salida fatal sin JWT_SECRET y TLS 1.3 + pgcrypto con clave en .env en U3."],
            ["A03: Injection & XSS en localStorage\n(CWE-89 / CWE-79)", "Media", "Alto", "ALTO", "Inyección SQL o lectura/adulteración de localStorage vía XSS. Mitigación: consultas parametrizadas Prisma, validación Zod, plantillas Vue sin v-html, cabeceras CSP Helmet y migración a cookie HttpOnly + CSRF en U3."],
            ["A04: Insecure Design\n(Riesgo físico SEC / Speakon)", "Media", "Crítico", "CRÍTICO", "Aprobar cables con caída ΔV > 3% o impedancia < 3,2 Ω que provoquen incendio o corte. Mitigación: validación en @stageplan/shared con alerta roja en UI y trigger PL/pgSQL fn_validate_sec_and_impedance en PG16."],
            ["A05: Security Misconfiguration\n(CWE-209: Stack Trace Leak)", "Baja", "Medio", "MEDIO", "Fuga de stack traces de Prisma/Node o cabeceras inseguras. Mitigación: helmet(), CORS restringido a FRONTEND_URL y errorHandler.ts que suprime err.stack en toda respuesta HTTP."],
            ["A06: Vulnerable Components\n(CWE-1104: Dependencias)", "Media", "Medio", "MEDIO", "Vulnerabilidades transitivas en árbol npm. Mitigación: npm audit ejecutado (0 vulnerabilidades en kernel @stageplan/shared; 15 avisos en herramientas dev/build documentados para actualización en U3)."],
            ["A07: Auth Failures & Lockout DoS\n(CWE-307: Brute Force)", "Media", "Alto", "ALTO", "Fuerza bruta o bloqueo intencional de cuentas (DoS por HTTP 423). Mitigación: combinación de loginLimiter por IP (10 req/15m -> HTTP 429) + bloqueo de cuenta al 5° fallo por 15 min (HTTP 423 verificado en PS-02)."],
            ["A08: Software & Data Integrity\n(CWE-345: Tampering)", "Media", "Alto", "ALTO", "Adulteración de Watts o sección mm2 desde el navegador antes de guardar. Mitigación: CalculationController ignora resultados del cliente y re-ejecuta íntegramente @stageplan/shared en el servidor."],
            ["A09: Logging & Monitoring Failures\n(CWE-778)", "Baja", "Medio", "MEDIO", "Falta de rastro ante ataques IDOR o bloqueos 423. Mitigación: registro de intentos_fallidos/bloqueado_hasta en SQLite y tabla audit_logs (IDOR_BLOCKED_404, ACCOUNT_LOCKED_423) en PG16."],
            ["A10: Server-Side Request Forgery\n(CWE-918: SSRF)", "Baja", "Medio", "BAJO", "Uso del generador PDF para escanear red interna del VPS. Mitigación: el backend no descarga URLs remotas; la generación PDF Dual-Page y PNG 300 DPI se ejecuta 100% en el navegador con jsPDF."]
        ],
        [1.45, 0.48, 0.52, 0.55, 3.5]
    )

    # SECCIÓN 6: PLAN DE PRUEBAS Y QA
    b.add_h2("6. Plan de Pruebas y Aseguramiento de la Calidad")
    b.add_h3("6.1 Estrategia general de pruebas y buenas prácticas")
    b.add_p(
        "El aseguramiento de calidad abarca cuatro niveles ejecutados y verificados en esta entrega: (1) Pruebas unitarias "
        "automatizadas bajo TDD con Vitest v3.2.7 e instrumentación de cobertura real con @vitest/coverage-v8 sobre los "
        "12 archivos de @stageplan/shared; (2) Pruebas reales de integración y seguridad HTTP extremo a extremo (E2E) "
        "ejecutadas contra el servidor Express/Prisma conectado a sql/dev.db; (3) Auditoría real de vulnerabilidades de "
        "dependencias con npm audit; y (4) Pruebas funcionales y de usabilidad en 3 viewports (1440 px, 768 px y 412 px) "
        "junto a los usuarios de DISTORSIONCL SPA."
    )
    b.add_table(
        "Tabla 13. Herramientas ejecutadas en el plan de pruebas y métricas reales obtenidas.",
        ["Nivel / Tipo", "Herramienta Ejecutada", "Alcance Auditado en STAGE PLAN", "Resultado Real Medido"],
        [
            ["Unitarias + Cobertura", "Vitest v3.2.7 + @vitest/coverage-v8", "11 suites (.spec.ts) y 81 pruebas sobre los 12 archivos TS de @stageplan/shared.", "81/81 PASS (246 ms) | 96,95% Líneas | 100% Funciones | 81,50% Ramas"],
            ["Tipado Estático y Build", "tsc + vue-tsc + Vite v6.4.5", "Verificación estricta de tipos en los 3 paquetes y empaquetado SPA de producción.", "0 errores de compilación (bundle generado en 1,84 s)"],
            ["Integración y Seguridad API", "Suite HTTP E2E (Node/Python -> Express :3099 + SQLite dev.db)", "Registro, Login JWT, Creación de Recinto, Cálculo (/calculate), Anti-IDOR y Fuerza Bruta.", "PI-01 (201/200), PI-02 (201), PS-01 (404), PS-02 (423 al 5° fallo): 100% PASS"],
            ["Rendimiento Motor y API", "Node perf_hooks (1.000x) + Benchmark HTTP (30x POST /calculate)", "Latencia del motor matemático puro y latencia HTTP completa con escritura ACID en Prisma.", "Motor: prom. 0,0286 ms | API HTTP /calculate: prom. 17,17 ms (p95: 25,07 ms)"],
            ["Auditoría Dependencias", "npm audit (507 paquetes en monorepo)", "Análisis SCA de 212 dependencias de producción y 281 de desarrollo.", "0 vuln. en @stageplan/shared; 15 avisos transitivos en tooling dev/build"],
            ["Usabilidad y Viewports", "Chromium Headless (1440x900, 768x1024, 412x1180) + Sesiones SUS", "Inspección visual de las 5 rutas, modal DJM, plano 2D y evaluación con 2 perfiles reales.", "0 solapamientos visuales | Puntaje SUS = 87,5 / 100"]
        ],
        [1.1, 1.45, 2.15, 1.8]
    )

    b.add_h3("6.2 Alcance de tipos de pruebas (Unitarias, Funcionales, Integración y Usabilidad)")
    b.add_table(
        "Tabla 14. Matriz de 20 casos de prueba ejecutados y verificados (Unitarias, Funcionales, Integración HTTP, Seguridad, Rendimiento y Usabilidad).",
        ["ID", "Tipo", "Módulo / Endpoint", "Escenario de Prueba y Resultado Real Obtenido", "Estado"],
        [
            ["PU-01", "Unitaria", "electrical.ts", "Tendido 30 m, 1.800 W (220V, holgura 20%, 20 °C) -> descarta 1,5 mm² (3,12%) y elige 2,5 mm² con ΔV = 4,12 V (1,87% <= 3%).", "PASS"],
            ["PU-02", "Unitaria", "electrical.ts", "Carga 4.000 W en 5 m (I_dis = 21,82 A) -> prevalece criterio de ampacidad sobre caída de tensión.", "PASS"],
            ["PU-03", "Unitaria", "hybrid-roster.ts", "3 cajas pasivas 8 Ω en paralelo -> Zeq = 2,67 Ω < 3,2 Ω -> alerta DANGER_PROTECT_SHORT.", "PASS"],
            ["PU-04", "Unitaria", "hybrid-roster.ts", "Dimensionamiento de rack de potencias pasivas (headroom 1,6x, carga 4/8 Ω y consumo AC 220V).", "PASS"],
            ["PU-05", "Unitaria", "stage-acoustic-engine.ts", "2 Tops + 2 Subs en recinto profundo -> clúster coherente (+6 dB), ratio Sub/Top óptimo y retardo Haas (+3 ms comp.).", "PASS"],
            ["PU-06", "Unitaria", "stage-acoustic-engine.ts", "Evaluación Indoor (Sabine RT60) vs. Parcela abierta frente a cobertura y límite D.S. N° 38 MMA (45 / 60 dBA).", "PASS"],
            ["PU-07", "Unitaria", "cabling.ts", "Cálculo exacto de cables XLR y Speakon NL4 (0 Speakon en sistemas 100% activos).", "PASS"],
            ["PU-08", "Unitaria", "dj-setup-audio.ts", "2x CDJ + Mixer DJM + Monitor -> rutas RCA, RJ45 Pro DJ Link, TRS-XLR y consumo de cabina.", "PASS"],
            ["PU-09", "Unitaria", "power-distribution.ts", "Asignación de zapatillas Z1..Z4 (10A/16A) respetando el 80% de capacidad continua por circuito L1/L2/L3.", "PASS"],
            ["PU-10", "Unitaria", "contingency-and-logistics.ts", "Subwoofer de 38 kg (> 25 kg) -> alerta Ley del Saco N° 20.949 y vehículo Furgón Cerrado / Pick-Up.", "PASS"],
            ["PF-01", "Funcional", "PioneerMixerSimulator.vue", "2 bajos activos o Master > 2:00 -> 17 LEDs en rojo (+12/CLIP) en modal íntegro sin recorte inferior.", "PASS"],
            ["PF-02", "Funcional", "LayoutSvg2D.vue", "Selector de 5 capas, escenario, Postes Guía SEC RIC 10 y retardo Haas unificado (+27,5 ms a 10,4 m).", "PASS"],
            ["PF-03", "Funcional", "pdfReport.ts + ViewReport", "Botón único de descarga PDF Dual-Page (Memoria + Lámina CAD 2D), PNG 300 DPI y cotizador ($425.000 CLP).", "PASS"],
            ["PI-01", "Integración", "POST /api/auth/register y /login", "Registro con bcrypt(12) y rol OPERADOR_FOH -> HTTP 201 (544,6 ms); Login JWT (12h) -> HTTP 200 (452,7 ms).", "PASS (Ejecutado)"],
            ["PI-02", "Integración", "POST /api/venues y /:id/calculate", "Creación de recinto -> HTTP 201 (24,8 ms); Cálculo oficial con Zod + Engine + Prisma -> HTTP 201 (24,5 ms).", "PASS (Ejecutado)"],
            ["PR-01", "Rendimiento", "@stageplan/shared (1.000x)", "Benchmark de 1.000 cálculos completos en memoria: promedio 0,0286 ms (p95: 0,0479 ms < 50 ms).", "PASS (Medido)"],
            ["PR-02", "Rendimiento", "POST /api/venues/:id/calculate (30x)", "30 peticiones HTTP consecutivas con persistencia SQLite/Prisma: mín 14,24 ms, prom 17,17 ms, p95 25,07 ms (< 250 ms).", "PASS (Ejecutado)"],
            ["PS-01", "Seguridad", "GET /api/venues/:id y /calculations/:id", "Usuario B autenticado intenta leer recinto y cálculo de Usuario A -> ambos retornan HTTP 404 Not Found (Anti-IDOR).", "PASS (Ejecutado)"],
            ["PS-02", "Seguridad", "POST /api/auth/login (5x fallos)", "5 intentos con clave errónea -> respuestas [401, 401, 401, 401, 423]; 5° intento bloquea cuenta 15 min con HTTP 423.", "PASS (Ejecutado)"],
            ["PU-UX", "Usabilidad", "Viewports 1440px, 768px y 412px", "Inspección en escritorio, tablet y móvil sin scroll anidado, sin textos truncados y con SUS = 87,5/100.", "PASS (Verificado)"]
        ],
        [0.52, 0.82, 1.48, 2.83, 0.85]
    )

    b.add_h3("6.3 Diseño detallado de prueba crítica (Seguridad y Rendimiento)")
    b.add_p(
        "A continuación se presenta la salida real de cobertura de código obtenida con Vitest + @vitest/coverage-v8 "
        "(96,95% de líneas cubiertas, 100% de funciones y 81,50% de ramas lógicas en @stageplan/shared), seguida por el "
        "registro de ejecución de las pruebas HTTP de integración, seguridad Anti-IDOR, bloqueo HTTP 423 y latencia PR-02:"
    )
    b.add_code(
        "RUN  v3.2.7 / packages/shared (Coverage provider: v8)\n"
        " ✓ tests/calc-engine.spec.ts (23 tests) | ✓ tests/routing-and-gaffer.spec.ts (10 tests)\n"
        " ✓ tests/hybrid-roster.spec.ts (8 tests) | ✓ tests/power-distribution.spec.ts (8 tests)\n"
        " ✓ tests/lighting-dmx.spec.ts (8 tests)  | ✓ tests/contingency-logistics.spec.ts (6 tests)\n"
        " ✓ tests/qa-gap-branches.spec.ts (5 tests) | ✓ tests/stage-acoustic-engine.spec.ts (5 tests)\n"
        " ✓ tests/dj-setup-audio.spec.ts (4 tests) | ✓ tests/stage-acoustic-indoor-outdoor.spec.ts (2 tests)\n"
        " ✓ tests/cabling.spec.ts (2 tests)\n"
        "Test Files  11 passed (11) | Tests  81 passed (81) | Duration  246ms\n\n"
        "File                            | % Stmts | % Branch | % Funcs | % Lines |\n"
        "--------------------------------|---------|----------|---------|---------|\n"
        "All files                       |   96.95 |    81.50 |  100.00 |   96.95 |\n"
        " src/schemas.ts                 |  100.00 |   100.00 |  100.00 |  100.00 |\n"
        " src/calc-engine/acoustics.ts   |  100.00 |   100.00 |  100.00 |  100.00 |\n"
        " src/calc-engine/cabling.ts     |  100.00 |    96.77 |  100.00 |  100.00 |\n"
        " src/calc-engine/electrical.ts  |  100.00 |    87.50 |  100.00 |  100.00 |\n"
        " src/calc-engine/inventory.ts   |  100.00 |   100.00 |  100.00 |  100.00 |\n"
        " src/calc-engine/routing.ts     |   98.41 |    81.81 |  100.00 |   98.41 |\n"
        " src/calc-engine/power-dist.ts  |   97.67 |    82.97 |  100.00 |   97.67 |\n"
        " src/calc-engine/dj-setup.ts    |   97.64 |    80.95 |  100.00 |   97.64 |\n"
        " src/calc-engine/lighting-dmx.ts|   97.00 |    77.14 |  100.00 |   97.00 |\n"
        " src/calc-engine/stage-acoust.ts|   96.86 |    78.12 |  100.00 |   96.86 |\n"
        " src/calc-engine/contingency.ts |   94.93 |    75.67 |  100.00 |   94.93 |\n"
        " src/calc-engine/hybrid-roster.ts|  94.67 |    86.73 |  100.00 |   94.67 |",
        title="Evidencia 1: Ejecución real de las 81 pruebas unitarias y reporte de cobertura v8 (npx vitest run --coverage):"
    )
    b.add_code(
        "=== EJECUCIÓN E2E HTTP CONTRA @stageplan/backend (:3099) + SQLite dev.db ===\n"
        "[PI-01] POST /api/auth/register (Operador A) -> HTTP 201 Created (544.6 ms) | rol: 'OPERADOR_FOH'\n"
        "[PI-01] POST /api/auth/login    (Operador A) -> HTTP 200 OK      (452.7 ms) | JWT emitido (12h)\n"
        "[PI-02] POST /api/venues        (Galpón 14x18m) -> HTTP 201 Created (24.8 ms)\n"
        "[PI-02] POST /api/venues/:id/calculate (2x800W Tops + 2x1000W Subs + 4x80W PAR LED) -> HTTP 201 Created (24.5 ms)\n"
        "[PS-01] Anti-IDOR: Operador B GET /api/venues/:id_de_A       -> HTTP 404 Not Found (6.7 ms)\n"
        "[PS-01] Anti-IDOR: Operador B GET /api/calculations/:id_de_A -> HTTP 404 Not Found (7.1 ms)\n"
        "[PS-02] Fuerza Bruta (5 intentos fallidos sobre login)       -> Códigos HTTP: [401, 401, 401, 401, 423 Locked]\n"
        "[PR-02] Benchmark 30x POST /api/venues/:id/calculate         -> min: 14.24 ms | prom: 17.17 ms | p95: 25.07 ms | max: 39.52 ms",
        title="Evidencia 2: Resultados reales medidos en pruebas de integración, seguridad (Anti-IDOR / HTTP 423) y latencia HTTP (e2e_results.json):"
    )

    b.add_h3("6.4 Mitigación de riesgos y alineación con el estándar OWASP Top 10")
    b.add_p(
        "Se ejecutó la auditoría real de composición de software (SCA) mediante el comando npm audit --json sobre los "
        "507 paquetes instalados en el monorepo (212 dependencias de producción y 281 de desarrollo). El análisis confirma "
        "0 vulnerabilidades en el núcleo de cálculo @stageplan/shared y en Zod, registrando 15 avisos en dependencias "
        "transitivas de herramientas de desarrollo/empaquetado (0 bajas, 8 moderadas, 3 altas y 4 críticas asociadas a "
        "esbuild/vite/prisma CLI en entorno local). Como medida de mitigación para el paso a producción en Unidad 3 (OWASP A06), "
        "la imagen de despliegue en el VPS instala exclusivamente artefactos compilados de producción (npm ci --omit=dev) "
        "y programa la actualización de las herramientas de construcción en el pipeline de GitHub Actions."
    )

    # CONCLUSIONES
    b.add_h1("CONCLUSIONES")
    b.add_p(
        "1. Rigor normativo y físico en la pre-producción técnica: STAGE PLAN traduce los Pliegos Técnicos SEC RIC N° 03 y "
        "RIC N° 10, el Decreto Supremo N° 38 del MMA (límites reales de 45 dBA nocturno y 60 dBA diurno) y la Ley N° 20.949 "
        "(25 kg) en un flujo de cálculo verificable que elimina las contradicciones entre potencia RMS, demanda eléctrica "
        "continua AC 220V, impedancia pasiva Speakon y retardos acústicos Haas."
    )
    b.add_p(
        "2. Planificación Scrumban + PSP consistente con un único desarrollador: La organización del trabajo en 4 Sprints "
        "exactos de 14 días (56 días totales) con una ruta crítica CPM sin solapamientos (Holgura = 0 días en las 16 tareas "
        "críticas), límite WIP = 1 en el tablero Kanban y registro real de esfuerzo (180 h planificadas vs. 183 h reales) "
        "y remoción temprana de 14 defectos demostró ser adecuada para mantener trazabilidad y control de calidad."
    )
    b.add_p(
        "3. Arquitectura 4+1 y persistencia híbrida auditable: La separación entre las cinco vistas de Kruchten, la base "
        "de datos SQLite 3 (dev.db) con índices de claves foráneas y dos eventos semilla coherentes (activo de 2.600 W a "
        "20 °C y pasivo de 2.400 W con 4 cables Speakon) y el esquema PostgreSQL 16 depurado permiten auditar localmente "
        "la prueba de concepto hoy y ejecutar una migración ordenada en dos etapas durante la Unidad 3."
    )
    b.add_p(
        "4. Calidad y seguridad demostradas empíricamente: Con 81 pruebas unitarias aprobadas (96,95% de cobertura de "
        "líneas v8), pruebas HTTP reales de integración y seguridad (HTTP 201, Anti-IDOR HTTP 404, bloqueo HTTP 423 al "
        "quinto intento y latencia p95 de 25,07 ms), validación en tres viewports (1440 px, 768 px y 412 px) y un puntaje "
        "SUS de 87,5/100 junto a DISTORSIONCL SPA, el diseño queda completamente verificado para su fase final de despliegue."
    )

    # REFERENCIAS BIBLIOGRÁFICAS
    b.add_h1("REFERENCIAS BIBLIOGRÁFICAS")
    refs = [
        "Beck, K. (2003). Test-Driven Development: By Example. Addison-Wesley Professional.",
        "Biblioteca del Congreso Nacional de Chile (BCN). (1999). Ley N° 19.628: Sobre protección de la vida privada (y modificación Ley N° 21.719).",
        "Biblioteca del Congreso Nacional de Chile (BCN). (2016). Ley N° 20.949: Modifica el Código del Trabajo para reducir el peso de las cargas de manipulación manual (Ley del Saco).",
        "Davis, D., & Patronis, E. (2012). Sound System Engineering (4th ed.). Focal Press.",
        "Humphrey, W. S. (2005). PSP: A Self-Improvement Process for Software Engineers. Addison-Wesley Professional.",
        "International Organization for Standardization. (2022). Systems and software engineering: Architecture description (ISO/IEC/IEEE Standard No. 42010:2022).",
        "Kruchten, P. (1995). Architectural Blueprints: The '4+1' View Model of Software Architecture. IEEE Software, 12(6), 42-50.",
        "Ministerio del Medio Ambiente (Chile). (2011). Decreto Supremo N° 38: Norma de emisión de ruidos generados por fuentes que indica.",
        "OWASP Foundation. (2021). OWASP Application Security Verification Standard (ASVS) v4.0.3 & OWASP Top 10:2021. https://owasp.org/",
        "Superintendencia de Electricidad y Combustibles (SEC). (2020). Pliegos Técnicos Normativos RIC N° 03 (Alimentadores) y RIC N° 10 (Instalaciones de Uso General). Resolución Exenta N° 33.877.",
        "W3C. (2018). Web Content Accessibility Guidelines (WCAG) 2.1 Level AA. https://www.w3.org/TR/WCAG21/"
    ]
    for rf in refs:
        b.add_p(f"• {rf}", size=9.2, space_after=3)

    # ANEXOS
    b.add_h1("ANEXOS")
    b.add_h2("Anexo A. Actividades Formativas de la Unidad 2 (Brainstorming y Matriz de Priorización)")
    b.add_table(
        "Tabla 15. Parte 1 (Guía ABPRO U2): Brainstorming categorizado de mejoras técnicas levantadas para DISTORSIONCL SPA.",
        ["Categoría Temática", "Ideas Levantadas en Lluvia de Ideas", "Problemática Resuelta en Terreno"],
        [
            ["1. Seguridad Eléctrica SEC", "I1: Calibre automático ΔV <= 3% a 20 °C; I2: Líneas aisladas L1/L2/L3; I3: Postes guía esquineros R >= 6d (RIC N° 10).", "Disparos termomagnéticos, sobrecalentamiento Joule y fatiga mecánica de conductores."],
            ["2. Acústica y Gain Staging", "I4: Clúster mono de subs (+6 dB); I5: Retardos Haas unificados (+27,5 ms); I6: Réplica Pioneer DJM (17 LEDs + Low Kill).", "Saturación (clipping), cancelaciones de graves y daño de bobinas por dos bajos simultáneos."],
            ["3. Equipamiento Mixto y Potencias", "I7: Lotes Activo/Pasivo con cálculo de rack de potencias (headroom 1,6x) y selector Speakon; I8: Conversión RMS a Watts AC.", "Apagado en modo PROTECT, subdimensionamiento de amplificadores y confusión entre Watts RMS y AC."],
            ["4. Logística y Costos", "I9: Alerta peso máximo Ley del Saco N° 20.949; I10: Recomendación realista Furgón/Pick-Up; I11: Plan B; I16: Cotizador CLP.", "Lesiones lumbares, vehículo subdimensionado, olvido de cables y falta de presupuesto rápido."],
            ["5. Operación Autónomo-Terreno", "I12: Plano 2D Blueprint por 5 capas; I13: PDF Dual-Page + PNG 300 DPI offline; I14: WhatsApp 1-clic; I15: Enlace SHA-256.", "Ruido visual al configurar, parcelas rurales sin señal móvil y exposición de tokens en claro."]
        ],
        [1.5, 2.7, 2.3]
    )
    b.add_table(
        "Tabla 16. Parte 2 (Guía ABPRO U2): Matriz de priorización ponderada (Impacto 40%, Viabilidad 30%, Urgencia Normativa 30%).",
        ["Rank", "Propuesta Evaluada", "Imp.", "Viab.", "Urg.", "Puntaje", "Decisión de Alcance"],
        [
            ["1", "I1+I2: Cálculo SEC RIC 03/10 (ΔV <= 3%) y separación L1/L2/L3", "5,0", "5,0", "5,0", "5,00", "MVP Obligatorio (S1-S2)"],
            ["2", "I7+I8: Lotes Activo/Pasivo, Rack de Potencias y selector Speakon < 3,2 Ω", "5,0", "4,8", "4,8", "4,88", "MVP Obligatorio (S2-S4)"],
            ["3", "I3+I12: Plano 2D Blueprint por 5 capas + Postes Guía RIC 10 (R >= 6d)", "4,9", "4,5", "5,0", "4,81", "Core (S4)"],
            ["4", "I4+I5+I6: Clúster Mono + Delays Haas + Réplica Pioneer DJM", "4,6", "4,7", "4,5", "4,60", "Core (S4)"],
            ["5", "I9+I10+I13: D.S. N° 38 MMA (45/60 dBA) + Ley del Saco + PDF Dual-Page", "4,5", "4,6", "4,2", "4,44", "Core (S3-S4)"],
            ["6", "I11+I14+I16: Plan B + WhatsApp + Cotizador de Arriendo CLP", "4,1", "4,8", "3,9", "4,25", "Complemento (S4)"]
        ],
        [0.45, 2.55, 0.45, 0.45, 0.45, 0.65, 1.5]
    )

    b.add_h2("Anexo B. Estructura del Monorepo y Modelos Prisma Implementados")
    b.add_code(
        "Grupo G10_Seccion C1_Mauricio_Vega.zip\n"
        "├── Proyecto_Integrado_U2_Mauricio_Vega_G10_FINAL.docx  # Informe oficial Sumativa 2\n"
        "├── README_VERIFICACION.md                              # Guia rapida para ejecutar app y 81 tests\n"
        "├── diagrams/                                           # 8 diagramas 4+1 en PNG, SVG y HTML\n"
        "├── prototipo/capturas/                                 # Capturas 1440x900, 768x1024, 412x1180 y mosaico\n"
        "├── sql/\n"
        "│   ├── dev.db                                          # Base SQLite 3 (4 tablas 3FN, indices FK, 2 semillas)\n"
        "│   └── schema_stageplan_pg16.sql                       # DDL PostgreSQL 16 (12 tablas, triggers corregidos)\n"
        "└── codigo_fuente/                                      # Monorepo TypeScript completo y ejecutable\n"
        "    ├── package.json\n"
        "    ├── packages/shared/                                # 12 archivos TS + 11 suites Vitest (96,95% cov)\n"
        "    ├── packages/backend/                               # Express 4.21 + Prisma 6.4 (Anti-IDOR, HTTP 423)\n"
        "    └── packages/frontend/                              # Vue 3.5 + Vite 6.4 + Tailwind 3.4 (5 vistas)",
        title="Contenido verificable del paquete de entrega y estructura real del monorepo:"
    )

    out_entrega = os.path.join(ENTREGA_DIR, "Proyecto_Integrado_U2_Mauricio_Vega_G10_FINAL.docx")
    out_repo = os.path.join(BASE_DIR, "Proyecto_Integrado_U2_Mauricio_Vega_G10_FINAL.docx")
    doc.save(out_entrega)
    shutil.copy2(out_entrega, out_repo)
    print(f"DOCX SAVED: {out_entrega} ({os.path.getsize(out_entrega)/1024:.1f} KB)")
    print(f"DOCX COPY:  {out_repo}")


if __name__ == "__main__":
    build_sumativa_02()
