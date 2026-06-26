from __future__ import annotations

from pathlib import Path
from textwrap import wrap

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path("/Users/annadaines/Desktop/IOS/AccesabilityMetro")
ARTIFACTS = ROOT / "artifacts"
ASSETS = ARTIFACTS / "chapter2_full_assets"
SCREENSHOTS = ARTIFACTS / "screenshots"
OUTPUT = ARTIFACTS / "РПЗ_Раздел_2_Решение_задачи.docx"

PAGE_WIDTH_DXA = 11906
CONTENT_WIDTH_DXA = 9638
TABLE_INDENT_DXA = 0
CELL_MARGIN_DXA = 100

INK = "111111"
MUTED = "5B6573"
BLUE = "1F5F99"
LIGHT_BLUE = "EAF3FA"
LIGHT_GRAY = "F2F4F6"
LIGHT_GREEN = "EAF6EF"
LIGHT_ORANGE = "FFF1DF"
LIGHT_RED = "FCECEC"


def set_run_font(run, name="Times New Roman", size=14, bold=None, italic=None, color=INK):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=CELL_MARGIN_DXA, start=CELL_MARGIN_DXA, bottom=CELL_MARGIN_DXA, end=CELL_MARGIN_DXA):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def set_table_geometry(table, widths_dxa):
    total = sum(widths_dxa)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl_pr = table._tbl.tblPr

    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(total))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), str(TABLE_INDENT_DXA))
    tbl_ind.set(qn("w:type"), "dxa")

    tbl_layout = tbl_pr.find(qn("w:tblLayout"))
    if tbl_layout is None:
        tbl_layout = OxmlElement("w:tblLayout")
        tbl_pr.append(tbl_layout)
    tbl_layout.set(qn("w:type"), "fixed")

    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)

    for row in table.rows:
        for index, cell in enumerate(row.cells):
            width = widths_dxa[index]
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            cell.width = Cm(width / 567)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def add_page_field(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, separate, text, end])


def configure_document(doc):
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.first_line_indent = Cm(1.25)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    for style_name, size, alignment in (
        ("Heading 1", 16, WD_ALIGN_PARAGRAPH.CENTER),
        ("Heading 2", 15, WD_ALIGN_PARAGRAPH.LEFT),
        ("Heading 3", 14, WD_ALIGN_PARAGRAPH.LEFT),
    ):
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(INK)
        style._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.paragraph_format.alignment = alignment
        style.paragraph_format.first_line_indent = Cm(0)
        style.paragraph_format.line_spacing = 1.5
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.widow_control = True

    if "Report Caption" not in doc.styles:
        style = doc.styles.add_style("Report Caption", 1)
        style.font.name = "Times New Roman"
        style.font.size = Pt(14)
        style.font.color.rgb = RGBColor.from_string(INK)
        style._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        style.paragraph_format.first_line_indent = Cm(0)
        style.paragraph_format.line_spacing = 1.0
        style.paragraph_format.space_before = Pt(3)
        style.paragraph_format.space_after = Pt(8)

    if "Code Listing" not in doc.styles:
        style = doc.styles.add_style("Code Listing", 1)
        style.font.name = "Menlo"
        style.font.size = Pt(9.5)
        style.font.color.rgb = RGBColor.from_string(INK)
        style._element.rPr.rFonts.set(qn("w:ascii"), "Menlo")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Menlo")
        style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        style.paragraph_format.first_line_indent = Cm(0)
        style.paragraph_format.left_indent = Cm(0.4)
        style.paragraph_format.right_indent = Cm(0.4)
        style.paragraph_format.line_spacing = 1.0
        style.paragraph_format.space_before = Pt(4)
        style.paragraph_format.space_after = Pt(6)

    footer = section.footer
    footer_p = footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_p.paragraph_format.first_line_indent = Cm(0)
    add_page_field(footer_p)
    for run in footer_p.runs:
        set_run_font(run, size=12)

    doc.core_properties.title = "Глава 2. Решение задачи: Accessibility Metro"
    doc.core_properties.subject = "Архитектура, данные, алгоритмы, интерфейс, SQLite и тестирование iOS-приложения"
    doc.core_properties.author = "Accessibility Metro"
    doc.core_properties.keywords = "SwiftUI, iOS, метро, доступность, маршрутизация, SQLite"


class ReportBuilder:
    def __init__(self, doc):
        self.doc = doc
        self.figure = 0
        self.table = 0
        self.listing = 0

    def heading(self, text, level):
        p = self.doc.add_paragraph(style=f"Heading {level}")
        p.add_run(text)
        return p

    def body(self, text, bold_lead=None):
        p = self.doc.add_paragraph(style="Normal")
        if " 2." in text and any(stem in text.lower() for stem in ("рисунк", "таблиц", "листинг")):
            p.paragraph_format.keep_with_next = True
        if bold_lead and text.startswith(bold_lead):
            first, rest = text.split(bold_lead, 1)
            run = p.add_run(first)
            set_run_font(run, size=14, bold=True)
            run = p.add_run(rest)
            set_run_font(run, size=14)
        else:
            run = p.add_run(text)
            set_run_font(run, size=14)
        return p

    def bodies(self, texts):
        for text in texts:
            self.body(text)

    def note(self, title, text, fill=LIGHT_BLUE):
        p = self.doc.add_paragraph(style="Normal")
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.keep_together = True
        lead = p.add_run(f"{title}. ")
        set_run_font(lead, size=14, bold=True)
        run = p.add_run(text)
        set_run_font(run, size=14)

    def equation(self, text, explanation=None):
        p = self.doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(5)
        run = p.add_run(text)
        set_run_font(run, name="Cambria Math", size=14, italic=True)
        if explanation:
            self.body(explanation)

    def code(self, title, code_text):
        self.listing += 1
        cap = self.doc.add_paragraph(style="Report Caption")
        cap.paragraph_format.keep_with_next = True
        cap.add_run(f"Листинг 2.{self.listing} – {title}")
        p = self.doc.add_paragraph(style="Code Listing")
        p.paragraph_format.keep_together = True
        p_pr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), LIGHT_GRAY)
        p_pr.append(shd)
        run = p.add_run(code_text)
        set_run_font(run, name="Menlo", size=9.5)

    def figure_image(self, image_path, caption, width_cm=15.7, alt_text=None):
        self.figure += 1
        p = self.doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        run = p.add_run()
        shape = run.add_picture(str(image_path), width=Cm(width_cm))
        doc_pr = shape._inline.docPr
        doc_pr.set("descr", alt_text or caption)
        cap = self.doc.add_paragraph(style="Report Caption")
        cap.add_run(f"Рисунок 2.{self.figure} – {caption}")
        return self.figure

    def table_data(self, caption, headers, rows, widths, font_size=11):
        self.table += 1
        cap = self.doc.add_paragraph(style="Report Caption")
        cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        cap.paragraph_format.keep_with_next = True
        cap.add_run(f"Таблица 2.{self.table} – {caption}")
        table = self.doc.add_table(rows=1, cols=len(headers))
        widths_dxa = [round(CONTENT_WIDTH_DXA * w / sum(widths)) for w in widths]
        widths_dxa[-1] += CONTENT_WIDTH_DXA - sum(widths_dxa)
        set_table_geometry(table, widths_dxa)
        table.style = "Table Grid"
        set_repeat_table_header(table.rows[0])
        for index, header in enumerate(headers):
            cell = table.rows[0].cells[index]
            set_cell_shading(cell, LIGHT_GRAY)
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(header)
            set_run_font(run, size=font_size, bold=True)
        for row_values in rows:
            row = table.add_row()
            prevent_row_split(row)
            for index, value in enumerate(row_values):
                cell = row.cells[index]
                p = cell.paragraphs[0]
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.alignment = (
                    WD_ALIGN_PARAGRAPH.CENTER
                    if len(str(value)) < 16 and index == 0
                    else WD_ALIGN_PARAGRAPH.LEFT
                )
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(0)
                run = p.add_run(str(value))
                set_run_font(run, size=font_size)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)
        return self.table

    def page_break(self):
        self.doc.add_page_break()


def font(size=26, bold=False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def multiline_center(draw, box, text, fnt, fill=INK, spacing=6):
    if isinstance(fill, str) and len(fill) == 6 and not fill.startswith("#"):
        fill = f"#{fill}"
    x1, y1, x2, y2 = box
    lines = []
    max_chars = max(10, int((x2 - x1) / (fnt.size * 0.56)))
    for paragraph in text.split("\n"):
        lines.extend(wrap(paragraph, max_chars) or [""])
    joined = "\n".join(lines)
    bbox = draw.multiline_textbbox((0, 0), joined, font=fnt, spacing=spacing, align="center")
    width = bbox[2] - bbox[0]
    height = bbox[3] - bbox[1]
    draw.multiline_text(
        ((x1 + x2 - width) / 2, (y1 + y2 - height) / 2),
        joined,
        font=fnt,
        fill=fill,
        spacing=spacing,
        align="center",
    )


def box(draw, xy, title, subtitle="", fill="#FFFFFF", outline="#366A96", title_size=27, body_size=20):
    draw.rounded_rectangle(xy, radius=24, fill=fill, outline=outline, width=4)
    x1, y1, x2, y2 = xy
    title_box = (x1 + 18, y1 + 12, x2 - 18, y1 + 70)
    multiline_center(draw, title_box, title, font(title_size, True))
    if subtitle:
        multiline_center(draw, (x1 + 20, y1 + 70, x2 - 20, y2 - 14), subtitle, font(body_size), fill="#333333")


def arrow(draw, start, end, color="#526777", width=5):
    draw.line([start, end], fill=color, width=width)
    x1, y1 = start
    x2, y2 = end
    dx, dy = x2 - x1, y2 - y1
    length = max((dx * dx + dy * dy) ** 0.5, 1)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    tip = (x2, y2)
    left = (x2 - ux * 22 + px * 10, y2 - uy * 22 + py * 10)
    right = (x2 - ux * 22 - px * 10, y2 - uy * 22 - py * 10)
    draw.polygon([tip, left, right], fill=color)


def new_canvas(title, size=(1800, 1050)):
    image = Image.new("RGB", size, "white")
    draw = ImageDraw.Draw(image)
    multiline_center(draw, (70, 20, size[0] - 70, 105), title, font(38, True))
    return image, draw


def make_architecture(path):
    image, draw = new_canvas("Многоуровневая архитектура Accessibility Metro")
    layers = [
        ("UI-слой", "SwiftUI-экраны и компоненты\nOnboarding · Map · Search · Favorites · Profile", "#FFF3E3", "#E3932E"),
        ("Слой состояния", "MetroAppStore\nединая точка координации пользовательских действий", "#EAF3FA", "#2E75B6"),
        ("Предметная логика", "RouteEngine · AccessibilityInstructionEngine\nMetroMapRenderModel", "#EAF6EF", "#3A9861"),
        ("Данные и хранение", "MetroRepository · HHMetroSeedProvider · MetroDatabase\nJSON-ресурсы · SQLite", "#F3EDFA", "#7A55A3"),
        ("Сервисный слой", "OSLog · AccessibilityID · дизайн-система", "#F2F4F6", "#65717C"),
    ]
    y = 135
    for index, (title, subtitle, fill, outline) in enumerate(layers):
        box(draw, (220, y, 1580, y + 145), title, subtitle, fill, outline, 29, 21)
        if index < len(layers) - 1:
            arrow(draw, (900, y + 145), (900, y + 180), "#526777")
        y += 180
    image.save(path)


def make_module_sequence(path):
    image, draw = new_canvas("Последовательность взаимодействия модулей при построении маршрута")
    xs = [170, 510, 850, 1190, 1530]
    titles = ["Пользователь", "SwiftUI", "MetroAppStore", "RouteEngine", "Repository / SQLite"]
    for x, title in zip(xs, titles):
        box(draw, (x - 125, 125, x + 125, 225), title, "", "#F7FAFC", "#55738B", 23, 18)
        draw.line((x, 225, x, 970), fill="#AAB7C1", width=3)
    events = [
        (0, 1, 300, "выбор «Откуда» / «Куда»"),
        (1, 2, 400, "setFrom / setTo"),
        (2, 4, 500, "получение станций и связей"),
        (2, 3, 600, "buildRoute(profile)"),
        (3, 4, 700, "adjacency + параметры станции"),
        (3, 2, 800, "MetroRouteResult"),
        (2, 1, 900, "@Published route"),
    ]
    for start, end, y, label in events:
        arrow(draw, (xs[start], y), (xs[end], y), "#2E75B6", 4)
        multiline_center(draw, (min(xs[start], xs[end]) + 15, y - 48, max(xs[start], xs[end]) - 15, y - 5), label, font(18))
    image.save(path)


def make_user_data_pipeline(path):
    image, draw = new_canvas("Логика обработки пользовательских данных")
    items = [
        ("Действие", "выбор профиля,\nстанций или маршрута", "#FFF3E3", "#E3932E"),
        ("Валидация", "проверка станции,\nрежима выбора и состояния", "#EAF3FA", "#2E75B6"),
        ("Изменение state", "@Published-свойства\nMetroAppStore", "#EAF6EF", "#3A9861"),
        ("Вычисление", "поиск, маршрут,\nинструкции доступности", "#F3EDFA", "#7A55A3"),
        ("Сохранение", "profile и\nfavorite_routes", "#FCECEC", "#B45B5B"),
        ("Обновление UI", "реактивная перерисовка\nSwiftUI", "#EEF6F7", "#3E8790"),
    ]
    x = 70
    for index, (title, subtitle, fill, outline) in enumerate(items):
        box(draw, (x, 330, x + 245, 650), title, subtitle, fill, outline, 25, 19)
        if index < len(items) - 1:
            arrow(draw, (x + 245, 490), (x + 285, 490), "#526777")
        x += 285
    draw.rounded_rectangle((435, 760, 1365, 925), radius=25, fill="#F7FAFC", outline="#65717C", width=4)
    multiline_center(
        draw,
        (465, 775, 1335, 910),
        "Ошибки локального хранилища не блокируют интерфейс:\nсообщение сохраняется в storageError и отображается в профиле",
        font(23),
    )
    arrow(draw, (900, 760), (900, 665), "#65717C")
    image.save(path)


def make_data_model(path):
    image, draw = new_canvas("Основные модели предметной области")
    entities = [
        ((90, 150, 500, 410), "MetroLine", "id\nnameRu / nameEn\ncolorHex\norder", "#EAF3FA", "#2E75B6"),
        ((695, 130, 1110, 460), "MetroStation", "id · lineId · name\nx / y · order\nisInterchange\nStationAccessibility", "#EAF6EF", "#3A9861"),
        ((1300, 150, 1710, 410), "MetroConnection", "fromStationId\ntoStationId\nlineId · baseCost\nisTransfer", "#FFF3E3", "#E3932E"),
        ((260, 620, 720, 930), "UserProfile", "AccessibilityClass\nAccessibilityWeights\ncompletedOnboarding", "#F3EDFA", "#7A55A3"),
        ((1080, 620, 1540, 930), "FavoriteRoute", "id\nfromStationId\ntoStationId\ntitle · createdAt", "#FCECEC", "#B45B5B"),
    ]
    for xy, title, subtitle, fill, outline in entities:
        box(draw, xy, title, subtitle, fill, outline, 28, 21)
    arrow(draw, (500, 280), (695, 280), "#2E75B6")
    arrow(draw, (1110, 280), (1300, 280), "#3A9861")
    arrow(draw, (490, 620), (760, 455), "#7A55A3")
    arrow(draw, (1310, 620), (1120, 455), "#B45B5B")
    image.save(path)


def make_graph_model(path):
    image, draw = new_canvas("Представление метрополитена в виде взвешенного графа")
    nodes = {
        "A": (280, 410, "#EF3124"),
        "B": (570, 410, "#EF3124"),
        "C": (860, 410, "#EF3124"),
        "D": (860, 700, "#0072BA"),
        "E": (1150, 700, "#0072BA"),
        "F": (1440, 700, "#0072BA"),
    }
    draw.line((280, 410, 570, 410, 860, 410), fill="#EF3124", width=16)
    draw.line((860, 700, 1150, 700, 1440, 700), fill="#0072BA", width=16)
    draw.line((860, 410, 860, 700), fill="#8B8B8B", width=9)
    for name, (x, y, color) in nodes.items():
        draw.ellipse((x - 30, y - 30, x + 30, y + 30), fill="white", outline=color, width=10)
        multiline_center(draw, (x - 55, y - 85, x + 55, y - 40), name, font(24, True))
    multiline_center(draw, (365, 300, 755, 380), "обычные рёбра:\nbaseCost = 1,0", font(24))
    multiline_center(draw, (930, 520, 1240, 630), "ребро пересадки:\nbaseCost = 0,2\n+ полная accessibility-стоимость", font(23))
    multiline_center(draw, (250, 850, 1550, 970), "Вершина графа соответствует станции конкретной линии; пересадочный узел образуется специальными двунаправленными связями.", font(24))
    image.save(path)


def make_load_pipeline(path):
    image, draw = new_canvas("Конвейер подготовки локального набора метро")
    items = [
        ("metro.ru.json", "21 линия\n452 записи станций", "#F3EDFA", "#7A55A3"),
        ("JSONDecoder", "HHCity · HHLine\nHHStation", "#EAF3FA", "#2E75B6"),
        ("Нормализация", "координаты,\nпорядок станций,\nназвания", "#FFF3E3", "#E3932E"),
        ("Построение графа", "соседние станции,\nкольца,\nпересадки", "#EAF6EF", "#3A9861"),
        ("MetroRepository", "словари, adjacency,\nпоисковые индексы", "#EEF6F7", "#3E8790"),
    ]
    x = 70
    for index, item in enumerate(items):
        box(draw, (x, 310, x + 285, 660), *item, title_size=25, body_size=20)
        if index < len(items) - 1:
            arrow(draw, (x + 285, 485), (x + 355, 485))
        x += 355
    box(draw, (590, 785, 1210, 955), "Резервный сценарий", "при ошибке чтения применяется MetroSeed.moscow", "#FCECEC", "#B45B5B", 26, 21)
    arrow(draw, (900, 785), (900, 680), "#B45B5B")
    image.save(path)


def make_search_pipeline(path):
    image, draw = new_canvas("Организация поиска станции")
    items = [
        ("Исходная строка", "«Парк Культуры»", "#FFF3E3", "#E3932E"),
        ("Нормализация", "trim · case folding\nlowercased", "#EAF3FA", "#2E75B6"),
        ("Префиксы", "«п» · «па» · «пар»\nи префиксы слов", "#EAF6EF", "#3A9861"),
        ("Кэш результатов", "coreStationPrefixResults\n5 251 ключ", "#F3EDFA", "#7A55A3"),
        ("StationSearchItem", "станция · линия\nцвет линии", "#EEF6F7", "#3E8790"),
    ]
    x = 70
    for index, item in enumerate(items):
        box(draw, (x, 310, x + 285, 680), *item, title_size=25, body_size=20)
        if index < len(items) - 1:
            arrow(draw, (x + 285, 495), (x + 355, 495))
        x += 355
    image.save(path)


def make_dijkstra(path):
    image, draw = new_canvas("Алгоритм поиска маршрута минимальной сложности")
    steps = [
        ((650, 125, 1150, 235), "Проверка исходных станций", "#EAF3FA", "#2E75B6"),
        ((650, 285, 1150, 395), "Инициализация distance, previous и queue", "#F3EDFA", "#7A55A3"),
        ((650, 445, 1150, 555), "Выбор вершины с минимальным distance", "#EAF6EF", "#3A9861"),
        ((650, 605, 1150, 715), "Релаксация соседних рёбер", "#FFF3E3", "#E3932E"),
        ((650, 765, 1150, 875), "Восстановление пути и формирование шагов", "#EEF6F7", "#3E8790"),
    ]
    for index, (xy, title, fill, outline) in enumerate(steps):
        box(draw, xy, title, "", fill, outline, 24, 19)
        if index < len(steps) - 1:
            arrow(draw, (900, xy[3]), (900, steps[index + 1][0][1]))
    box(draw, (1250, 430, 1680, 690), "Критерий завершения", "достигнута конечная станция\nили очередь исчерпана", "#FCECEC", "#B45B5B", 25, 20)
    arrow(draw, (1150, 500), (1250, 500), "#B45B5B")
    draw.arc((400, 490, 1420, 900), start=55, end=245, fill="#526777", width=5)
    arrow(draw, (590, 515), (645, 510), "#526777")
    image.save(path)


def make_accessibility_formula(path):
    image, draw = new_canvas("Формирование стоимости станции с учётом профиля")
    labels = [
        ("Лестницы", "stairs × stairsScore"),
        ("Эскалатор", "escalator"),
        ("Лифт", "elevator"),
        ("Тактильность", "tactileNavigation"),
        ("Широкий проход", "wideGate"),
        ("Помощь", "staffHelp"),
        ("Пересадка", "transferComplexity × score"),
        ("Зазор платформы", "platformGap × score"),
    ]
    for index, (title, subtitle) in enumerate(labels):
        col = index % 4
        row = index // 4
        x = 80 + col * 430
        y = 180 + row * 270
        box(draw, (x, y, x + 360, y + 190), title, subtitle, "#F7FAFC", "#55738B", 23, 18)
        arrow(draw, (x + 180, y + 190), (900, 760), "#7B8790", 3)
    box(draw, (570, 760, 1230, 970), "stationCost", "max(0,1; сумма взвешенных признаков)", "#EAF6EF", "#3A9861", 29, 22)
    image.save(path)


def make_ui_navigation(path):
    image, draw = new_canvas("Навигационная структура пользовательского интерфейса")
    box(draw, (650, 125, 1150, 250), "RootView", "выбор onboarding / main", "#EAF3FA", "#2E75B6", 28, 20)
    box(draw, (150, 360, 550, 535), "OnboardingView", "первичная настройка профиля", "#FFF3E3", "#E3932E", 26, 19)
    box(draw, (700, 350, 1100, 525), "MainMetroView", "TabView", "#EAF6EF", "#3A9861", 27, 19)
    box(draw, (1250, 360, 1650, 535), "StationDetailsView", "модальный экран станции", "#F3EDFA", "#7A55A3", 25, 19)
    arrow(draw, (780, 250), (420, 360))
    arrow(draw, (1020, 250), (900, 350))
    arrow(draw, (1100, 440), (1250, 440))
    tabs = [
        ((130, 700, 520, 900), "MapScreen", "карта · маршрут · SearchScreen"),
        ((705, 700, 1095, 900), "FavoritesScreen", "сохранённые маршруты"),
        ((1280, 700, 1670, 900), "ProfileScreen", "режим и факторы доступности"),
    ]
    for xy, title, subtitle in tabs:
        box(draw, xy, title, subtitle, "#F7FAFC", "#55738B", 25, 18)
        arrow(draw, (900, 525), ((xy[0] + xy[2]) / 2, xy[1]))
    image.save(path)


def make_sqlite_schema(path):
    image, draw = new_canvas("Схема локального хранилища SQLite")
    box(draw, (180, 220, 780, 780), "profile", "id INTEGER PK CHECK(id = 1)\naccessibility_class TEXT\nweights_json TEXT\ncompleted_onboarding INTEGER", "#EAF3FA", "#2E75B6", 30, 23)
    box(draw, (1020, 220, 1620, 780), "favorite_routes", "id TEXT PK\nfrom_station_id TEXT\nto_station_id TEXT\ntitle TEXT\ncreated_at REAL", "#EAF6EF", "#3A9861", 30, 23)
    multiline_center(draw, (570, 820, 1230, 960), "Таблицы независимы: справочник метро хранится в JSON и не дублируется в SQLite.", font(24))
    image.save(path)


def make_test_strategy(path):
    image, draw = new_canvas("Стратегия проверки приложения")
    box(draw, (650, 145, 1150, 300), "Маршрутизация", "контроль графа, стоимости и пересадок", "#FCECEC", "#B45B5B", 27, 20)
    box(draw, (480, 360, 1320, 520), "Доступность", "сравнение профилей и инструкций", "#FFF3E3", "#E3932E", 28, 20)
    box(draw, (310, 585, 1490, 745), "Пользовательский интерфейс", "экраны, навигация, состояния и идентификаторы", "#EAF3FA", "#2E75B6", 28, 20)
    box(draw, (140, 810, 1660, 970), "Функциональные сценарии и сборка", "запуск · поиск · сохранение · SQLite · сборка simulator SDK", "#EAF6EF", "#3A9861", 28, 20)
    image.save(path)


def build_diagrams():
    ASSETS.mkdir(parents=True, exist_ok=True)
    makers = {
        "architecture.png": make_architecture,
        "module_sequence.png": make_module_sequence,
        "user_data_pipeline.png": make_user_data_pipeline,
        "data_model.png": make_data_model,
        "graph_model.png": make_graph_model,
        "load_pipeline.png": make_load_pipeline,
        "search_pipeline.png": make_search_pipeline,
        "dijkstra.png": make_dijkstra,
        "accessibility_formula.png": make_accessibility_formula,
        "ui_navigation.png": make_ui_navigation,
        "sqlite_schema.png": make_sqlite_schema,
        "test_strategy.png": make_test_strategy,
    }
    for name, maker in makers.items():
        maker(ASSETS / name)


def section_intro(r):
    r.heading("2 Решение задачи", 1)


def section_architecture(r):
    r.heading("2.1 Архитектура системы", 2)
    r.bodies(
        [
            "Accessibility Metro представляет собой автономное iOS-приложение с многоуровневой архитектурой, включающей слой пользовательского интерфейса, слой управления состоянием, слой предметной логики, слой справочных данных и слой локального хранения. Обязательный серверный компонент отсутствует: справочник поставляется в составе приложения, граф формируется при инициализации репозитория, а пользовательские данные размещаются в каталоге Application Support. Основной поток информации проходит от SwiftUI-представлений через центральное состояние к предметной логике и обратно.",
            "В качестве организационной основы применяется однонаправленный поток данных. Пользовательское действие изменяет свойства MetroAppStore или вызывает его метод; объект состояния обращается к нужному сервису; результат записывается в свойство с атрибутом @Published; SwiftUI автоматически обновляет зависимые представления. Благодаря этому интерфейс не выполняет SQL-запросы и не содержит алгоритм поиска пути, а модуль предметной логики не зависит от конкретной компоновки визуальных элементов.",
        ]
    )
    r.heading("2.1.1 Общая архитектура мобильного приложения", 3)
    r.bodies(
        [
            "Точкой входа является структура SwiftMetroApp с атрибутом @main. При создании приложения она формирует единственный экземпляр MetroAppStore как @StateObject, предварительно инициализирует поисковые индексы MetroRepository и передаёт объект состояния в иерархию через environmentObject. Это гарантирует, что карта, поиск, избранные маршруты, профиль и карточка станции работают с одной и той же моделью выбранных станций и маршрута.",
            "Корневое представление RootView выполняет простое, но принципиально важное ветвление. Если сохранённый профиль содержит completedOnboarding = true, отображается MainMetroView; иначе пользователь попадает на OnboardingView. Следовательно, решение о первом запуске основано не на временном флаге конкретного экрана, а на данных, восстановленных из SQLite.",
            "Слой пользовательского интерфейса построен из функциональных представлений и повторно используемых компонентов. Первичная настройка, карта, поиск, избранные маршруты, профиль и сведения о станции реализованы соответственно структурами OnboardingView, MapScreen, SearchScreen, FavoritesScreen, ProfileScreen и StationDetailsView. Компоненты RouteSelectorPanel, RouteSummaryPanel, RouteStepRow, FavoriteRouteCard, StationSearchRow и MetroInfoSection уменьшают дублирование и позволяют изменять оформление отдельной функциональной части без переработки всего представления.",
            "Слой предметной логики включает RouteEngine, AccessibilityInstructionEngine и построитель MetroMapRenderModel. Первый компонент решает задачу поиска пути, второй переводит признаки станции в стоимость и текстовые инструкции, третий подготавливает визуальные узлы, рёбра и координаты для Canvas. Разделение расчётного и графического графов важно: маршрут использует идентификаторы реальных станций, а визуальная модель может объединять несколько станций пересадочного узла в один маркер.",
            "Слой данных представлен MetroRepository и HHMetroSeedProvider. Провайдер декодирует JSON, корректирует координаты, определяет пересадочные станции и создаёт двунаправленные связи. Репозиторий преобразует массивы в словари быстрого доступа, список смежности и кэш поисковых префиксов. Доступ к локальной базе инкапсулирован в MetroDatabase, поэтому остальные компоненты не зависят от деталей программного интерфейса библиотеки SQLite3.",
        ]
    )
    r.body(
        "Обобщённая схема взаимодействия перечисленных слоёв представлена на рисунке 2.1, а распределение ответственности между компонентами приведено в таблице 2.1."
    )
    r.figure_image(ASSETS / "architecture.png", "Общая архитектура мобильного приложения Accessibility Metro")
    r.table_data(
        "Слои архитектуры и их ответственность",
        ["Слой", "Основные компоненты", "Ответственность"],
        [
            ["Запуск", "SwiftMetroApp, RootView", "Инициализация общего состояния и выбор первого пользовательского сценария"],
            ["Интерфейс", "Представления и компоненты SwiftUI", "Отображение данных, обработка жестов и передача намерений пользователя"],
            ["Состояние", "MetroAppStore", "Координация сценариев, хранение выбранных станций, маршрута, профиля и ошибок"],
            ["Логика", "RouteEngine, AccessibilityInstructionEngine", "Расчёт пути, стоимости и рекомендаций"],
            ["Справочник", "HHMetroSeedProvider, MetroRepository", "Подготовка графа, быстрый доступ к сущностям и поиск"],
            ["Хранение", "MetroDatabase", "Миграция схемы, чтение и запись профиля и избранных маршрутов"],
            ["Диагностика", "AppLog, AccessibilityID", "Журналирование, интервальные метки производительности и стабильные идентификаторы элементов"],
        ],
        [2.5, 5.2, 9.3],
    )
    r.heading("2.1.2 Организация взаимодействия модулей", 3)
    r.bodies(
        [
            "Центральным координатором является MetroAppStore, объявленный @MainActor. Аннотация фиксирует требование изменять состояние интерфейса на главном акторе и согласуется с реактивной моделью SwiftUI. Хранилище не наследуется экраном и не создаётся в каждом представлении: оно передаётся через окружение, поэтому изменения выбранной станции сразу доступны карте, поиску и карточке маршрута.",
            "При выборе начальной станции вызывается метод setFrom, при выборе конечной — setTo. Оба метода проверяют принадлежность станции к поддерживаемому набору линий, завершают режим выбора endpointPickMode и вызывают rebuildRoute. Если одна из точек ещё не задана, маршрут сбрасывается в nil. Когда обе станции доступны, MetroAppStore запускает RouteEngine и записывает MetroRouteResult в публикуемое свойство route.",
            "Поиск не обращается к JSON при каждом вводимом символе. Свойство searchResults делегирует запрос MetroRepository, который возвращает StationSearchItem с самой станцией, названием и цветом линии. SearchScreen только строит список и передаёт выбранный объект обратно в selectEndpointStation. Благодаря этому представление не знает о нормализации строк и структуре индекса.",
            "Операции хранения выполняются синхронно через MetroDatabase. При запуске MetroAppStore загружает профиль и избранные маршруты; при изменении режима вызывает saveProfile; при добавлении маршрута создаёт FavoriteRoute и затем перечитывает отсортированный список. Ошибки не приводят к аварийному завершению: локализованное описание сохраняется в storageError и может быть показано пользователю в интерфейсе профиля.",
            "Для диагностики маршрутизации rebuildRoute создаёт интервальную метку route.rebuild и измеряет длительность с помощью ContinuousClock. В журнал записываются идентификаторы станций, достижимость, число станций и пересадок. Такой подход позволяет проводить последующее профилирование без размещения отладочной логики в пользовательском интерфейсе.",
        ]
    )
    r.body(
        "Последовательность обмена данными при выборе станций и построении маршрута показана на рисунке 2.2. Основные контракты между модулями и состав передаваемых данных приведены в таблице 2.2."
    )
    r.figure_image(ASSETS / "module_sequence.png", "Последовательность взаимодействия модулей при построении маршрута")
    r.table_data(
        "Контракты взаимодействия ключевых модулей",
        ["Отправитель", "Получатель", "Передаваемые данные", "Назначение"],
        [
            ["SwiftUI", "MetroAppStore", "MetroStation, RouteEndpoint, UserProfile", "Фиксация пользовательского намерения"],
            ["MetroAppStore", "MetroRepository", "Идентификатор или поисковая строка", "Получение станции, линии и поисковых результатов"],
            ["MetroAppStore", "RouteEngine", "fromStationId, toStationId, profile", "Построение маршрута"],
            ["RouteEngine", "AccessibilityInstructionEngine", "MetroStation и UserProfile", "Расчёт профильной стоимости"],
            ["MetroAppStore", "MetroDatabase", "UserProfile или FavoriteRoute", "Долговременное сохранение"],
            ["MetroAppStore", "SwiftUI", "@Published-состояние", "Реактивное обновление экрана"],
        ],
        [3.0, 3.5, 5.3, 5.2],
    )
    r.heading("2.1.3 Логика обработки пользовательских данных", 3)
    r.bodies(
        [
            "К пользовательским данным относятся выбранный класс доступности, набор весов, признак прохождения первичной настройки, начальная и конечная станции, открытая станция, строка поиска, активная вкладка и список избранных маршрутов. Не все эти данные требуют постоянного хранения. Профиль и избранное сохраняются между запусками, тогда как текущий маршрут и состояние модальных экранов существуют только в оперативной памяти.",
            "Разделение временных и постоянных данных снижает сложность схемы SQLite. Нет необходимости сериализовать каждый RouteStep или положение камеры карты: маршрут можно повторно вычислить по двум идентификаторам, а камера подстраивается под размер области отображения. В базе остаются только сведения, сохраняющие пользовательскую ценность после завершения сеанса.",
            "Входные данные проверяются на границе MetroAppStore и RouteEngine. Методы setFrom и setTo отклоняют станции МЦК и МЦД, если они не входят в поддерживаемый набор; RouteEngine повторно проверяет существование идентификаторов и принадлежность линий к основному метрополитену. Двойная проверка предотвращает построение некорректного пути при программном вызове алгоритма в обход интерфейса.",
            "Изменение профиля немедленно вызывает rebuildRoute. Это означает, что уже выбранный путь пересчитывается с новыми коэффициентами без дополнительной кнопки подтверждения. Пользователь видит непосредственную связь между режимом передвижения и результатом, а состояние приложения не содержит устаревший маршрут, рассчитанный для другого профиля.",
            "С точки зрения конфиденциальности приложение обрабатывает минимальный объём персональных сведений. Профиль описывает не личность, а режим маршрутизации; имя, адрес, геолокация и сетевые идентификаторы не сохраняются. База находится в sandbox приложения, а справочник метро не содержит пользовательской информации.",
        ]
    )
    r.body(
        "Разделение пользовательских данных по этапам обработки отражено на рисунке 2.3. Классификация свойств MetroAppStore по длительности хранения и назначению представлена в таблице 2.3."
    )
    r.figure_image(ASSETS / "user_data_pipeline.png", "Логика обработки пользовательских данных")
    r.table_data(
        "Классификация состояния MetroAppStore",
        ["Свойство", "Тип жизненного цикла", "Источник", "Использование"],
        [
            ["profile", "Постоянное", "Таблица SQLite profile", "Выбор коэффициентов и прохождение первичной настройки"],
            ["favorites", "Постоянное", "SQLite favorite_routes", "Экран сохранённых маршрутов"],
            ["fromStation / toStation", "Сеансовое", "Карта или поиск", "Входные вершины алгоритма"],
            ["route", "Вычисляемое", "RouteEngine", "Подсветка карты и пошаговая панель"],
            ["query", "Кратковременное", "TextField", "Фильтрация StationSearchItem"],
            ["selectedTab / selectedStation", "Навигационное", "Действия пользователя", "Управление вкладками и модальными представлениями"],
            ["storageError", "Диагностическое", "MetroDatabase", "Информирование о проблеме хранения"],
        ],
        [3.8, 3.2, 4.0, 6.0],
    )


def section_data(r):
    r.heading("2.2 Организация и подготовка исходных данных", 2)
    r.bodies(
        [
            "Маршрутизация возможна только при наличии согласованного описания линий, станций и связей. В Accessibility Metro исходный справочник размещён в файле metro.ru.json, а геометрия фоновой схемы уточняется ресурсом metro_schematic_points.json. При запуске эти данные преобразуются в строго типизированные Swift-модели.",
            "Файл справочника содержит сведения по нескольким городам; провайдер выбирает Москву по id = 1. В московской части находится 21 линия и 452 записи станций. Для расчётного ядра используется 16 линий и 281 станция: МЦК и четыре линии МЦД исключаются свойством isCoreMetro, тогда как остальные линии остаются доступными.",
            "Важно различать справочные и пользовательские данные. Станции не копируются в SQLite, поскольку они неизменны в пределах версии приложения и загружаются из ресурсов программного пакета. Это предотвращает рассинхронизацию двух источников и упрощает обновление: новая версия справочника поставляется вместе с новой сборкой.",
        ]
    )
    r.heading("2.2.1 Структура данных станций и линий метро", 3)
    r.bodies(
        [
            "Модель MetroLine содержит строковый идентификатор, русское и английское название, шестнадцатеричный цвет и порядок отображения. Цвет используется поисковыми строками и визуализацией карты, а порядок обеспечивает стабильную сортировку. Вычисляемое свойство isCoreMetro исключает линии с названием «МЦК» и префиксом «МЦД».",
            "MetroStation описывает станцию конкретной линии. Помимо идентификатора и названий, модель содержит lineId, координаты x и y, порядковый номер, признак пересадки и вложенную структуру StationAccessibility. Станции с одинаковым отображаемым названием на разных линиях остаются разными вершинами графа; это необходимо, чтобы явно представить пересадку отдельным ребром.",
            "Координаты исходного файла заданы широтой и долготой. HHMetroSeedProvider отбрасывает значения вне допустимого диапазона Москвы, а для некорректной точки использует среднее соседних координат или ближайшую валидную станцию. Далее долгота проецируется с поправкой cos(55,75°), после чего все точки масштабируются в рабочую область 2200 × 1360 с полями по 130 единиц.",
            "Для отрисовки применяется дополнительная схематическая разметка. MetroMapRenderModelBuilder объединяет станции пересадочного узла в VisualStationNode, но сохраняет отдельные VisualStationMarker и словарь pointByStationId. Такой компромисс позволяет показывать один читаемый маркер и одновременно корректно подсвечивать расчётную последовательность идентификаторов.",
            "StationAccessibility содержит логические признаки лифта, эскалатора, лестниц, тактильной навигации, широкого турникета и помощи персонала, а также числовые оценки количества ступеней, сложности пересадки и зазора платформы. В текущем прототипе эти значения формируются детерминированной функцией makeAccessibility. Поэтому они подходят для демонстрации алгоритма, но перед эксплуатацией должны быть заменены проверенными паспортами доступности станций.",
        ]
    )
    r.body(
        "Связи между основными моделями предметной области представлены на рисунке 2.4. Назначение их ключевых полей раскрыто в таблице 2.4, а количественные характеристики исходного справочника приведены в таблице 2.5."
    )
    r.figure_image(ASSETS / "data_model.png", "Структура основных моделей предметной области")
    r.table_data(
        "Поля моделей линии, станции и доступности",
        ["Модель", "Поле", "Тип", "Назначение"],
        [
            ["MetroLine", "id", "String", "Устойчивый идентификатор линии"],
            ["MetroLine", "colorHex", "String", "Цвет линии в формате #RRGGBB"],
            ["MetroStation", "lineId", "String", "Связь станции с линией"],
            ["MetroStation", "x, y", "Double", "Координаты на вычислительной схеме"],
            ["MetroStation", "order", "Int", "Порядок следования на линии"],
            ["MetroStation", "isInterchange", "Bool", "Признак участия в пересадочном узле"],
            ["StationAccessibility", "hasElevator и др.", "Bool", "Наличие инфраструктурного признака"],
            ["StationAccessibility", "stairsScore", "Double", "Оценка лестничной нагрузки"],
            ["StationAccessibility", "transferComplexity", "Double", "Сложность пересадочного узла"],
            ["StationAccessibility", "platformGap", "Double", "Оценка зазора у платформы"],
        ],
        [3.5, 4.2, 2.5, 6.8],
    )
    r.table_data(
        "Количественные характеристики встроенного справочника",
        ["Показатель", "Полный набор", "Core metro", "Комментарий"],
        [
            ["Линии", "21", "16", "Исключены МЦК и четыре МЦД"],
            ["Записи станций", "452", "281", "Одна пересадочная станция может иметь несколько записей"],
            ["Направленные связи", "1212", "684", "Обычные и пересадочные рёбра в обоих направлениях"],
            ["Станции с признаком пересадки", "194", "Входит в общий набор", "Определяются по нормализованным именам и специальным группам"],
            ["Ключи префиксного индекса", "7093", "5251", "Предварительно рассчитанные варианты поиска"],
        ],
        [5.1, 3.1, 3.1, 5.7],
    )
    r.heading("2.2.2 Описание пересадок и связей между станциями", 3)
    r.bodies(
        [
            "Структура MetroConnection представляет направленное ребро графа и хранит fromStationId, toStationId, lineId, baseCost и isTransfer. Для каждого физического перехода провайдер создаёт две записи: прямую и обратную. Поэтому RouteEngine не выполняет специальную инверсию ребра и получает всех соседей из списка смежности по идентификатору текущей вершины.",
            "Обычные связи создаются между соседними станциями одной линии после сортировки по полю order. Для Кольцевой линии, МЦК и Большой кольцевой линии дополнительно соединяются первая и последняя станции. При построении маршрутов МЦК затем исключается фильтром, однако исходный набор MetroSeed остаётся полным и допускает расширение без изменения модели.",
            "Пересадки определяются двумя способами. Сначала группируются станции с одинаковым нормализованным названием. Затем применяются явные группы для узлов, где названия различаются: «Охотный ряд — Театральная — Площадь Революции», «Чистые пруды — Тургеневская — Сретенский бульвар» и другие. Внутри группы формируется полный набор попарных связей.",
            "MetroStationNameNormalizer переводит строку в нижний регистр, заменяет «ё» на «е» и удаляет пробелы, дефисы, точки и скобки. Нормализация позволяет сопоставлять варианты написания «Библиотека им.Ленина» и «Библиотека им. Ленина», однако не решает семантические различия, поэтому для сложных узлов сохраняется явный перечень.",
            "Базовая стоимость движения по линии равна 1,0, а стоимость ребра пересадки — 0,2. Итоговая цена дополнительно зависит от целевой станции и профиля. Для пересадки учитывается полная stationCost, для обычного движения — 18 % этой стоимости. Такой коэффициент делает характеристики пересадочного узла существенно важнее характеристик промежуточной станции.",
        ]
    )
    r.body(
        "Принцип формирования обычных и пересадочных рёбер показан на рисунке 2.5. Состав используемых типов связей и правила расчёта их стоимости представлены в таблице 2.6."
    )
    r.figure_image(ASSETS / "graph_model.png", "Представление станций и пересадок в виде взвешенного графа")
    r.table_data(
        "Типы связей в графе метрополитена",
        ["Тип ребра", "Формирование", "Базовая стоимость", "Дополнительная стоимость"],
        [
            ["Движение по линии", "Между соседними станциями одной линии", "1,0", "0,18 × stationCost целевой станции"],
            ["Замыкание кольца", "Между последней и первой станциями кольцевой линии", "1,0", "Как для обычного движения"],
            ["Пересадка", "Между станциями одного пересадочного узла", "0,2", "Полная stationCost целевой станции"],
        ],
        [3.4, 6.2, 3.0, 4.4],
    )
    r.heading("2.2.3 Представление транспортной сети в виде графа", 3)
    r.bodies(
        [
            "Результат RouteEngine представлен структурой MetroRouteResult. Она содержит reachable, текстовое message, totalCost, transfersCount, stationsCount, последовательность stationIds и массив шагов RouteStep. Наличие как машинной последовательности, так и подготовленных шагов разделяет задачи карты и текстовой панели.",
            "stationIds используется для подсветки рёбер и маркеров на Canvas. RouteStep предназначен для человека и имеет тип start, ride, transfer или arrive. Шаг движения объединяет последовательность обычных рёбер одной линии, поэтому длинный участок не превращается в десятки однотипных строк. В subtitle указываются название линии, число станций и направление к конечной станции линии.",
            "При пересадке текущий участок движения по линии закрывается, добавляется отдельный шаг типа transfer и начинается новый участок. Количество пересадок увеличивается именно по рёбрам с признаком isTransfer, а не по изменению lineId. Это важно для сложных узлов, где две записи могут иметь одинаковое имя, но представляют разные платформы.",
            "Для совпадающих начальной и конечной станций движок возвращает достижимый результат с нулевой стоимостью, одной станцией и двумя шагами «Старт» и «Вы уже на месте». Для отсутствующего идентификатора формируется empty-результат «Станция не найдена», а при отсутствии пути — «Маршрут не найден». Таким образом, вызывающий код получает единый тип результата для успешного и ошибочного сценария.",
            "В текущей версии totalCost является безразмерной сложностью, а не временем поездки. Это прямо отражено в message результата: маршрут строится по минимальной сложности, время игнорируется. Интерфейс корректно подписывает показатель словом «Сложность», чтобы не создавать ложного ожидания точного прогноза минут.",
        ]
    )
    r.body(
        "Состав структуры MetroRouteResult, используемой для передачи рассчитанного пути в пользовательский интерфейс, приведён в таблице 2.7."
    )
    r.table_data(
        "Структура результата маршрутизации",
        ["Поле", "Тип", "Назначение"],
        [
            ["reachable", "Bool", "Признак существования маршрута"],
            ["message", "String", "Пояснение успешного или ошибочного результата"],
            ["totalCost", "Double", "Суммарная профильная сложность"],
            ["transfersCount", "Int", "Число использованных пересадочных рёбер"],
            ["stationsCount", "Int", "Количество станций в stationIds"],
            ["stationIds", "[String]", "Точный путь для подсветки карты"],
            ["steps", "[RouteStep]", "Сгруппированные пользовательские инструкции"],
        ],
        [4.0, 3.0, 10.0],
    )


def section_logic(r):
    r.heading("2.3 Реализация логики приложения", 2)
    r.bodies(
        [
            "Логика приложения образует последовательный локальный конвейер: чтение ресурсов, построение типизированного набора MetroSeed, индексирование, поиск станций, расчёт пути и форматирование результата. Каждый этап имеет собственную структуру данных и не зависит от визуального состояния конкретного представления.",
            "Наиболее вычислительно значимая операция — построение маршрута. Однако граф содержит 281 поддерживаемую станцию и 684 направленные связи, поэтому даже простая реализация алгоритма Дейкстры обеспечивает приемлемый отклик на мобильном устройстве. Дополнительно поисковая структура подготавливается один раз при запуске.",
        ]
    )
    r.heading("2.3.1 Загрузка и подготовка справочных данных", 3)
    r.bodies(
        [
            "HHMetroSeedProvider ищет ресурс metro.ru.json в составе программного пакета. Для Swift Package используется Bundle.module, а для приложения — Bundle(for:) с резервным переходом к Bundle.main. Такая реализация позволяет использовать одну предметную часть при разных способах упаковки проекта.",
            "Data(contentsOf:) считывает файл, JSONDecoder преобразует его в массив HHCity, после чего выбирается Москва. Если ресурс отсутствует, JSON повреждён или список городов пуст, провайдер регистрирует предупреждение и возвращает MetroSeed.moscow. Резервный набор содержит сокращённое, но связное описание линий и тем самым предотвращает полный отказ приложения.",
            "В процессе buildSeed создаются MetroLine и MetroStation. Цвет дополняется символом #, координаты преобразуются в локальную систему, а доступность генерируется функцией makeAccessibility. После определения пересадочных идентификаторов станции пересоздаются с актуальным isInterchange и пересчитанным набором признаков.",
            "Связи добавляются через единый метод addConnection, который сразу формирует прямое и обратное ребро. Set строковых ключей предотвращает дублирование, возникающее при пересечении автоматической группировки и явных transferNameGroups. Итоговый MetroSeed передаётся в MetroRepository.",
            "Конструктор репозитория формирует stationsById, linesById и список смежности adjacency. Эти словари заменяют последовательный просмотр массива доступом по ключу. Отдельно вычисляются coreStations и coreStationIds, что позволяет быстро ограничивать пользовательские сценарии поддерживаемыми линиями.",
            "Загрузка выполняется один раз при создании единственного экземпляра MetroRepository.shared. Метод preloadSearch обращается к заранее сформированным структурам и вызывается в SwiftMetroApp.init, чтобы при первом открытии поиска не возникала задержка, связанная с ленивой инициализацией.",
        ]
    )
    r.body(
        "Полная последовательность загрузки и преобразования справочных данных представлена на рисунке 2.6. Обобщённая реализация чтения ресурса приведена в листинге 2.1, а входы, результаты и защитные механизмы каждого этапа сведены в таблицу 2.8."
    )
    r.figure_image(ASSETS / "load_pipeline.png", "Конвейер загрузки и подготовки локальных данных")
    r.code(
        "Обобщённый алгоритм загрузки справочника",
        """func loadBundledSeed() -> MetroSeed {
    do {
        guard let url = bundle.url(forResource: "metro.ru",
                                   withExtension: "json") else {
            return .moscow
        }
        let cities = try JSONDecoder().decode(
            [HHCity].self,
            from: Data(contentsOf: url)
        )
        return buildSeed(from: cities.first(where: { $0.id == "1" })!)
    } catch {
        return .moscow
    }
}""",
    )
    r.table_data(
        "Этапы подготовки MetroRepository",
        ["Этап", "Вход", "Выход", "Защитный механизм"],
        [
            ["Чтение", "Ресурс программного пакета", "Data", "Проверка наличия URL"],
            ["Декодирование", "Данные JSON", "[HHCity]", "Обработка ошибки и резервный MetroSeed"],
            ["Преобразование", "HHCity", "MetroLine, MetroStation", "Коррекция невалидных координат"],
            ["Связи", "Станции и группы", "MetroConnection", "Дедупликация Set-ключом"],
            ["Индексирование", "MetroSeed", "Словари и список смежности", "Dictionary(uniqueKeysWithValues:)"],
            ["Поиск", "Станции", "Префиксный кэш", "Удаление повторов по station.id"],
        ],
        [3.3, 3.5, 4.7, 5.5],
    )
    r.heading("2.3.2 Реализация поиска начальной и конечной станции", 3)
    r.bodies(
        [
            "Поиск реализован в MetroRepository и возвращает не только MetroStation, но и StationSearchItem. Эта структура содержит название линии и её цвет, благодаря чему SearchScreen не выполняет дополнительные обращения к репозиторию для каждой строки списка.",
            "Для каждой станции создаётся StationSearchEntry с нормализованной строкой «русское название + английское название». Операция folding с параметрами caseInsensitive и diacriticInsensitive делает поиск нечувствительным к регистру и диакритике, затем строка переводится в нижний регистр и очищается от крайних пробелов.",
            "На этапе инициализации makePrefixResults формирует префиксы полной строки и каждого отдельного слова. Например, для «Парк культуры» индексируются «п», «па», «пар», а также префиксы второго слова. Для поддерживаемого набора станций подготовлено 5251 уникальное значение, содержащее 6904 ссылки на результаты.",
            "При вводе запроса сначала выполняется точный поиск нормализованного значения в словаре prefixResults. Это обеспечивает близкий к O(1) доступ для префиксов, сформированных заранее. Если запрос является произвольной подстрокой и ключ отсутствует, репозиторий выполняет contains по StationSearchEntry. При пустой строке возвращается полный список.",
            "SearchScreen использует ScrollView и LazyVStack, поэтому строки создаются по мере появления на экране. Нажатие по строке вызывает selectEndpointStation: в зависимости от endpointPickMode станция становится начальной или конечной. Дополнительные кнопки «От» и «До» в StationSearchRow позволяют выбрать роль напрямую.",
            "Отдельный индекс coreStationPrefixResults исключает неподдерживаемые линии ещё до отображения. В результате пользователь видит только допустимые варианты и не может сформировать заведомо некорректную пару станций.",
        ]
    )
    r.body(
        "Процесс формирования префиксного индекса и его использования при вводе запроса показан на рисунке 2.7. Оценка вычислительной сложности основных поисковых операций приведена в таблице 2.9."
    )
    r.figure_image(ASSETS / "search_pipeline.png", "Формирование и использование префиксного поискового индекса")
    r.table_data(
        "Оценка сложности операций поиска",
        ["Операция", "Структура", "Оценка", "Примечание"],
        [
            ["Пустой запрос", "Готовый массив items", "O(n) на выдачу", "Без фильтрации"],
            ["Известный префикс", "Dictionary<String, [Item]>", "В среднем O(1)", "Основной интерактивный сценарий"],
            ["Произвольная подстрока", "Массив StationSearchEntry", "O(n)", "Резервный сценарий contains"],
            ["Выбор результата", "MetroAppStore", "O(1)", "Присваивание станции и перестроение маршрута"],
        ],
        [4.0, 4.4, 3.3, 5.3],
    )
    r.heading("2.3.3 Реализация алгоритма построения маршрута", 3)
    r.bodies(
        [
            "RouteEngine решает задачу кратчайшего пути по неотрицательно взвешенному графу методом Дейкстры. Для каждой поддерживаемой станции создаётся расстояние Double.greatestFiniteMagnitude, начальной вершине присваивается ноль, а множество queue содержит идентификаторы ещё не обработанных станций.",
            "На каждой итерации из Set выбирается вершина с минимальным distance. Затем рассматриваются только связи, ведущие в вершины, которые остаются в queue. Для каждого ребра вычисляется candidate = distance[current] + edgeCost. Если новое значение меньше сохранённого, обновляются distance, previous и previousEdge.",
            "Реализация не использует двоичную кучу: поиск минимума выполняется методом queue.min. Поэтому теоретическая сложность составляет O(V² + E), где V — число станций, E — число связей. Для V = 281 это допустимо, но при расширении на наземный транспорт целесообразно заменить Set приоритетной очередью и получить O((V + E) log V).",
            "После достижения конечной станции путь восстанавливается в обратном направлении по previousEdge и previous. Массивы разворачиваются, затем formatRoute группирует обычные рёбра по линиям. Направление определяется сравнением индексов from и to в отсортированном массиве lineStations; терминалом становится первый или последний элемент линии.",
            "Итоговая стоимость является суммой edgeCost. Для обычного ребра к baseCost добавляется 0,18 stationCost целевой станции; для пересадки — полная stationCost. Все значения неотрицательны, поскольку stationCost ограничивается снизу 0,1, следовательно, условие применимости алгоритма Дейкстры выполняется.",
            "RouteEngine обрабатывает граничные случаи до запуска цикла. Отсутствующая станция, неподдерживаемая линия и совпадение концов маршрута получают определённый результат. Такая ранняя валидация сокращает количество специальных условий в основном алгоритме и делает поведение удобным для тестирования.",
        ]
    )
    r.body(
        "Последовательность обработки вершин и восстановления найденного пути представлена на рисунке 2.8. Псевдокод алгоритма приведён в листинге 2.2, а результаты обработки граничных ситуаций перечислены в таблице 2.10."
    )
    r.figure_image(ASSETS / "dijkstra.png", "Блок-схема построения маршрута методом Дейкстры")
    r.code(
        "Псевдокод построения пути минимальной сложности",
        """distance[start] = 0
queue = allCoreStationIds

while queue is not empty:
    current = vertex in queue with minimal distance
    remove current from queue
    if current == destination: break

    for edge in adjacency[current]:
        candidate = distance[current] + edgeCost(edge, profile)
        if candidate < distance[edge.to]:
            distance[edge.to] = candidate
            previous[edge.to] = current
            previousEdge[edge.to] = edge

restore path from destination through previousEdge
format path as start / ride / transfer / arrive steps""",
    )
    r.table_data(
        "Граничные случаи RouteEngine",
        ["Условие", "Результат", "Причина"],
        [
            ["Не найден from или to", "reachable = false, «Станция не найдена»", "Защита от неверного идентификатора"],
            ["Станция не относится к поддерживаемым линиям", "reachable = false", "Ограничение текущего набора линий"],
            ["from == to", "Стоимость 0, одна станция", "Маршрут не требует движения"],
            ["Конечная вершина не получила previousEdge", "«Маршрут не найден»", "Граф не содержит пути"],
            ["Путь найден", "stationIds и RouteStep", "Подсветка и пользовательские инструкции"],
        ],
        [5.5, 5.8, 5.7],
    )
    r.heading("2.3.4 Учет пересадок при формировании маршрута", 3)
    r.bodies(
        [
            "Пересадка представлена не сменой цвета линии, а специальным ребром с isTransfer = true. Это позволяет хранить собственную базовую стоимость и применять к целевой станции полный коэффициент доступности. В результате тяжёлый переход может быть обойдён даже тогда, когда альтернативный путь содержит больше перегонов.",
            "Во время форматирования ребро пересадки завершает накопленный участок движения по линии. В массив steps добавляется строка с парой станций «откуда → куда» и пояснением «Пересадка на …, учитываем доступность». Затем текущая линия сбрасывается, а новый участок начинается с целевой станции пересадки.",
            "Вычисление transfersCount основано на фактически пройденных рёбрах пересадки. Это даёт более точный показатель, чем подсчёт уникальных линий: сложный узел может включать последовательность из нескольких платформ, а переход внутри одной схемной группы должен оставаться видимым пользователю.",
            "Контрольный маршрут «Парк Победы — Театральная» для профилей с ограничениями проходит по Арбатско-Покровской линии до «Площади Революции» и использует одну пересадку. Для профиля без ограничений текущая модель стоимости может выбрать более дешёвую по формуле последовательность с несколькими короткими пересадками. Этот результат выявляет необходимость калибровки baseCost пересадки.",
            "Практическим улучшением является добавление независимого transferPenalty, который остаётся положительным даже для профиля noProblem, а также учёт времени перехода и длины коридора. Тогда стоимость будет отражать и доступность, и общее неудобство пересадки.",
        ]
    )
    r.body(
        "Влияние выбранного профиля на количество станций, пересадок и итоговую сложность контрольного маршрута отражено в таблице 2.11."
    )
    r.table_data(
        "Пример влияния профиля на маршрут «Парк Победы — Театральная»",
        ["Профиль", "Станций", "Пересадок", "Сложность", "Характер результата"],
        [
            ["Слабовидящий", "6", "1", "15,29", "Прямой ход по синей линии и одна пересадка"],
            ["Колясочник", "6", "1", "54,18", "Та же геометрия, повышенная профильная стоимость"],
            ["Ограниченная мобильность", "6", "1", "33,81", "Та же геометрия, иной вес лестниц и эскалатора"],
            ["Без ограничений", "8", "4", "4,25", "Низкая стоимость ребра пересадки создаёт лишние пересадки"],
        ],
        [4.1, 2.7, 2.7, 3.0, 5.5],
    )
    r.note(
        "Выявленное ограничение",
        "В профиле noProblem все пользовательские веса равны нулю, stationCost ограничивается значением 0,1, а baseCost пересадки равен 0,2. Поэтому отдельные маршруты с большим числом пересадок могут получить меньшую формальную стоимость, чем движение по линии. В промышленной версии необходим базовый штраф за пересадку и калибровка на реальных временных данных.",
        LIGHT_ORANGE,
    )
    r.heading("2.3.5 Учет параметров доступности", 3)
    r.bodies(
        [
            "AccessibilityInstructionEngine использует один набор признаков для двух задач: числовой оценки и текстового объяснения. stationCost влияет на алгоритм, а stationInstruction формирует три рекомендации для выбранного класса пользователя. Благодаря этому причина штрафа может быть представлена на карточке станции понятным языком.",
            "Веса сгруппированы в AccessibilityWeights: stairs, escalator, elevator, tactileNavigation, wideGate, transferComplexity, platformGap и staffHelp. Положительный коэффициент увеличивает сложность, отрицательный поощряет наличие полезной инфраструктуры. Итог ограничивается снизу 0,1, чтобы рёбра графа оставались положительными.",
            "Для пользователя на коляске лестницы получают вес 5,0, отсутствие прямого штрафа за лифт компенсируется отрицательным коэффициентом elevator = −4,0, а широкий турникет — −2,4. Для слабовидящего пользователя наиболее выгодны тактильная навигация и помощь персонала. Для ограниченной мобильности значимы лестницы, эскалаторы и лифты.",
            "Класс noProblem задаёт нулевые веса. Он отключает профильную дифференциацию, но не отменяет минимальную стоимость 0,1. Этот режим полезен как базовая линия при сравнении результатов, хотя выявленная особенность transfer baseCost требует корректировки.",
            "Текстовые инструкции формируются ветвлением по AccessibilityClass. Например, при наличии лифта пользователь на коляске получает рекомендацию использовать его как основной путь, а при наличии лестниц — избегать станции как точки пересадки. Слабовидящему пользователю сообщается о тактильной линии, помощи персонала и зазоре платформы.",
            "featureRows возвращает шесть пар «название — наличие» и используется карточкой станции для компактной сетки параметров. Логика отображения не дублирует названия признаков и остаётся согласованной с расчётным модулем.",
        ]
    )
    r.equation(
        "Cstation = max(0,1; Σ wi · fi)",
        "Здесь wi — коэффициент активного профиля, fi — числовое или бинарное значение признака станции. Для ребра пересадки итоговая стоимость равна baseCost + Cstation, для обычного ребра — baseCost + 0,18 · Cstation.",
    )
    r.body(
        "Состав признаков, участвующих в вычислении профильной стоимости станции, показан на рисунке 2.9. Значения весовых коэффициентов для поддерживаемых режимов маршрутизации приведены в таблице 2.12."
    )
    r.figure_image(ASSETS / "accessibility_formula.png", "Составляющие профильной стоимости станции")
    r.table_data(
        "Весовые коэффициенты профилей доступности",
        ["Параметр", "Слабовидящий", "Колясочник", "Ограниченная мобильность", "Без ограничений"],
        [
            ["Лестницы", "1,0", "5,0", "3,2", "0"],
            ["Эскалатор", "0,7", "1,8", "−1,0", "0"],
            ["Лифт", "0,2", "−4,0", "−2,4", "0"],
            ["Тактильная навигация", "−2,2", "−0,2", "−0,2", "0"],
            ["Широкий проход", "−0,2", "−2,4", "−0,8", "0"],
            ["Сложность пересадки", "1,2", "1,8", "1,4", "0"],
            ["Зазор платформы", "0,9", "2,2", "1,5", "0"],
            ["Помощь персонала", "−1,4", "−1,0", "−0,8", "0"],
        ],
        [4.7, 3.0, 3.0, 3.9, 2.4],
    )
    r.note(
        "Статус исходных признаков",
        "Текущая функция makeAccessibility генерирует демонстрационные признаки по идентификатору, порядку станции и факту пересадки. Она подтверждает работоспособность персонализированного алгоритма, но не является официальной картой доступности Московского метрополитена. Перед практическим внедрением значения должны пройти верификацию по актуальным паспортам станций и полевым обследованиям.",
        LIGHT_RED,
    )


def section_ui(r):
    r.heading("2.4 Разработка пользовательского интерфейса", 2)
    r.bodies(
        [
            "Пользовательский интерфейс реализован декларативно с помощью SwiftUI. Основная композиция строится из NavigationStack, TabView, модальных представлений sheet, а также ScrollView, List и Canvas. Состояние не копируется в локальные модели отдельных представлений, а читается из MetroAppStore, что обеспечивает согласованное поведение при переходах.",
            "Визуальный стиль использует системные цвета iOS, тонкий материал и скруглённые панели. Расширение metroGlassPanel создаёт фон .thinMaterial, малоконтрастную границу и мягкую тень. Акцентные цвета имеют функциональный смысл: синий обозначает основной action, оранжевый — начало маршрута, зелёный — назначение, красный — ошибку.",
            "Карта отрисовывается с помощью Canvas в асинхронном режиме. Для перемещения, масштабирования и выбора станции применяются соответственно DragGesture, MagnifyGesture и SpatialTapGesture. MetroMapCamera преобразует координаты между моделью и интерфейсом, ограничивает смещение offset и автоматически вписывает границы coreBounds в доступную область отображения.",
            "Основная навигация содержит три вкладки: карта, избранные маршруты и профиль. Поиск и сведения о станции открываются модально, поэтому пользователь сохраняет контекст карты. Сводная панель маршрута также представлена модальным элементом с несколькими вариантами высоты и не блокирует взаимодействие с картой.",
        ]
    )
    r.body(
        "Общая структура переходов между основными разделами приложения и модальными представлениями показана на рисунке 2.10."
    )
    r.figure_image(ASSETS / "ui_navigation.png", "Навигационная структура пользовательского интерфейса приложения")
    r.heading("2.4.1 Интерфейс первичной настройки профиля", 3)
    r.bodies(
        [
            "OnboardingView отображается, пока profile.completedOnboarding не равен true. Экран предлагает четыре понятных режима: «Слепой / слабовидящий», «Колясочник», «Тяжело передвигаюсь» и «Нормально хожу». Рядом с названием показана краткая характеристика того, что будет учитываться в маршруте.",
            "Выбранный режим хранится в локальном @State selected и по умолчанию равен limitedMobility. Активная строка получает светлый фон и заполненный checkmark.circle, остальные строки сохраняют нейтральное состояние. Кнопка «Начать» вызывает finishOnboarding, создаёт UserProfile с коэффициентами по умолчанию и сохраняет его в SQLite.",
            "Макет ограничен максимальной шириной 520 пунктов, поэтому остаётся читаемым на iPhone и не растягивается чрезмерно на iPad. Для адаптации текста к доступной ширине используются minimumScaleFactor и lineLimit. Кнопке присвоен идентификатор доступности onboarding.start, а каждому варианту — динамический идентификатор onboarding.option.<class>.",
            "Первичная настройка намеренно не запрашивает медицинские детали. Пользователь выбирает практический режим, который можно изменить позже в профиле. Это снижает порог начала работы и соответствует принципу минимизации собираемых данных.",
        ]
    )
    r.body(
        "Внешний вид интерфейса первичной настройки и расположение вариантов профиля представлены на рисунке 2.11."
    )
    r.figure_image(SCREENSHOTS / "01_onboarding.png", "Экран первичной настройки профиля доступности", width_cm=7.2)
    r.heading("2.4.2 Организация главного окна и навигации", 3)
    r.bodies(
        [
            "MainMetroView представляет собой TabView с тремя разделами. Активная вкладка хранится в store.selectedTab, поэтому программное открытие маршрута из избранного может вернуть пользователя к карте. Для вкладок используются системные символы map, star и person.crop.circle.",
            "Главной рабочей областью является MapScreen. В нижней части карты располагается RouteSelectorPanel с двумя кнопками выбора станций и круглой кнопкой обмена направлений. После построения появляется кнопка «Маршрут», открывающая сводную панель.",
            "RouteSelectorPanel показывает название выбранной станции или текст «Выберите станцию». Оранжевая и зелёная маркировка помогает различать отправление и назначение не только по расположению. Метод swapStations меняет ссылки и немедленно пересчитывает путь.",
            "Панель RouteSummaryPanel отображает сложность, число пересадок и станций, первые шесть элементов RouteStep и кнопку сохранения. Если шагов больше, выводится количество скрытых элементов. Такое ограничение сохраняет компактность нижней панели, а её расширенное состояние позволяет просмотреть дополнительные сведения.",
        ]
    )
    r.body(
        "Главное окно приложения с интерактивной картой, панелью выбора станций и нижней навигацией представлено на рисунке 2.12."
    )
    r.figure_image(SCREENSHOTS / "02_map.png", "Главный экран приложения с интерактивной картой метро", width_cm=7.2)
    r.heading("2.4.3 Интерфейс поиска и выбора станций", 3)
    r.bodies(
        [
            "SearchScreen открывается как модальное представление при установке endpointPickMode. В верхней части находится поле поиска с пиктограммой magnifyingglass и кнопкой очистки. Отключение автокоррекции и автоматической капитализации предотвращает непредсказуемую замену названий.",
            "Результаты выводятся в LazyVStack. StationSearchRow содержит цветовой маркер линии, название станции, подпись линии и две контрастные кнопки «От» и «До». Пользователь может нажать всю строку для текущего режима выбора либо явно определить роль станции.",
            "Данные обновляются реактивно при изменении store.query. Поскольку типичный префикс извлекается из кэша, интерфейс не требует индикатора загрузки и не блокируется сетевым запросом. На контрольном запросе «Парк» отображаются «Парк культуры», «Парк Победы», «Филёвский парк» и одноимённые записи разных линий.",
            "Список имеет accessibilityIdentifier search.list, а строки и кнопки получают идентификаторы на основе station.id. Эти значения позволяют автоматизировать сценарий: открыть поиск, ввести запрос, выбрать начальную станцию и проверить появление её названия в RouteSelectorPanel.",
        ]
    )
    r.body(
        "Результат работы поискового интерфейса для контрольного запроса «Парк» представлен на рисунке 2.13."
    )
    r.figure_image(SCREENSHOTS / "03_search.png", "Экран поиска станций по запросу «Парк»", width_cm=7.2)
    r.heading("2.4.4 Интерактивная карта и отображение маршрута", 3)
    r.bodies(
        [
            "MetroMapView сочетает фоновую PDF-схему и поверхностный слой маршрута. Фон масштабируется вместе с камерой, а активный путь рисуется двумя штрихами: широкой полупрозрачной чёрной подложкой и оранжевой линией. Такое обрамление сохраняет контраст на разноцветной схеме.",
            "Маркеры начала и назначения окрашиваются в metroRoute и metroDestination. Для остальных активных станций применяется цвет линии. Размер маркера и наличие подписи зависят от масштаба; в обзорном режиме показываются только необходимые элементы, что уменьшает визуальный шум.",
            "MetroMapRenderModel отделяет вычисление геометрии от функции draw. Builder формирует visualNodes, stationMarkers, graphEdges и bounds один раз, а Canvas использует готовые значения. Это снижает объём работы на каждом кадре жеста масштабирования.",
            "На рисунке 2.14 показан маршрут «Комсомольская — Парк культуры» для режима ограниченной мобильности. На карте выделена последовательность станций, а нижняя кнопка сообщает об общей длине в восемь станций.",
        ]
    )
    r.figure_image(SCREENSHOTS / "04_route.png", "Карта с построенным маршрутом и выделенными станциями", width_cm=7.2)
    r.heading("2.4.5 Представление информации о станции", 3)
    r.bodies(
        [
            "При нажатии ближайший маркер определяется в координатах модели с радиусом, обратно пропорциональным масштабу. Если станция найдена, MapScreen присваивает её свойству selectedStation центрального состояния и открывает StationDetailsView в модальном представлении.",
            "Информационная карточка содержит название станции, цвет и название линии, признак пересадочного узла, перечень инфраструктурных характеристик и рекомендации для активного профиля. Значения берутся из StationAccessibility, а текстовые инструкции формируются AccessibilityInstructionEngine, поэтому представление не дублирует расчётную логику.",
            "Ниже выводятся соседние станции и доступные переходы. Это позволяет использовать приложение не только для построения маршрута, но и как локальный справочник по структуре выбранного участка метрополитена.",
            "Кнопки «Отсюда» и «Сюда» назначают открытую станцию начальной или конечной точкой, закрывают модальное представление и инициируют перестроение маршрута при наличии второй точки. Таким образом, пользователь может сформировать путь непосредственно через взаимодействие с картой.",
        ]
    )
    r.body(
        "Пример информационной карточки с параметрами станции и действиями выбора начальной или конечной точки представлен на рисунке 2.15."
    )
    r.figure_image(SCREENSHOTS / "05_station.png", "Модальная карточка станции «Комсомольская»", width_cm=7.2)
    r.heading("2.4.6 Управление избранными маршрутами", 3)
    r.bodies(
        [
            "FavoritesScreen отображает ContentUnavailableView, если список пуст, и List с FavoriteRouteCard при наличии записей. Пустое состояние не выглядит ошибкой: пользователь получает пояснение «Сохраните маршрут с карты».",
            "Карточка восстанавливает названия по идентификаторам через MetroRepository, поэтому сохранённый title используется только как резерв. Оранжевая и зелёная точки повторяют цветовую семантику начала и конца маршрута, а дата показывает момент сохранения.",
            "Нажатие вызывает openFavorite: MetroAppStore находит обе станции, проверяет их принадлежность к поддерживаемому набору и строит маршрут для текущего профиля. Благодаря повторному расчёту сохранённое направление автоматически учитывает изменившиеся весовые коэффициенты. В базе не хранится устаревшая стоимость или последовательность шагов.",
            "Удаление реализовано с помощью swipeActions с ролью destructive и без полного свайпа. MetroDatabase удаляет запись по id, после чего MetroAppStore перечитывает список. Такой сценарий исключает расхождение между отображаемым массивом и фактическим содержимым таблицы.",
        ]
    )
    r.body(
        "Отображение сохранённого направления в разделе избранных маршрутов показано на рисунке 2.16."
    )
    r.figure_image(SCREENSHOTS / "06_favorites.png", "Экран избранных маршрутов", width_cm=7.2)
    r.heading("2.4.7 Интерфейс настройки профиля пользователя", 3)
    r.bodies(
        [
            "ProfileScreen показывает текущий режим, список всех вариантов и факторы, учитываемые в маршруте. Пользователь может изменить профиль одним нажатием; выбранная строка отмечается checkmark и получает светлый фон.",
            "Названия на экране сделаны разговорными: «Плохо вижу», «На коляске», «Тяжело идти», «Без ограничений». Внутренняя модель при этом использует стабильные enum-значения blindLowVision, wheelchair, limitedMobility и noProblem, которые сохраняются в SQLite.",
            "Раздел «Учитывается в маршруте» формируется адаптивной LazyVGrid. Набор чипов зависит от класса: для коляски показываются лифты, проходы и лестницы; для слабовидящего пользователя — тактильность, помощь и платформа. Это делает профиль прозрачным и объясняет смысл выбранного режима.",
            "Если операции хранения завершились ошибкой, внизу появляется storageErrorMessage с красным цветом. Ошибка не скрывается и не блокирует смену режима в памяти. Для производственной версии дополнительно целесообразно предложить повтор сохранения.",
        ]
    )
    r.body(
        "Интерфейс изменения режима маршрутизации и перечень учитываемых факторов представлены на рисунке 2.17. Ключевые элементы управления, подготовленные для автоматизированной проверки, приведены в таблице 2.13."
    )
    r.figure_image(SCREENSHOTS / "07_profile.png", "Экран профиля и выбора режима маршрутизации", width_cm=7.2)
    r.table_data(
        "Ключевые элементы интерфейса и идентификаторы доступности",
        ["Экран", "Элемент", "Accessibility identifier", "Назначение"],
        [
            ["Onboarding", "Кнопка «Начать»", "onboarding.start", "Завершение первичной настройки"],
            ["Onboarding", "Вариант профиля", "onboarding.option.<class>", "Выбор режима"],
            ["Map", "Canvas карты", "map.canvas", "Проверка наличия основного экрана"],
            ["Map", "Выбор отправления", "route.from", "Открытие поиска начальной станции"],
            ["Map", "Выбор назначения", "route.to", "Открытие поиска конечной станции"],
            ["Map", "Обмен станций", "route.swap", "Проверка перестановки концов"],
            ["Route", "Панель маршрута", "route.summary", "Проверка построенного результата"],
            ["Route", "Сохранение", "route.save", "Добавление в избранное"],
            ["Search", "Список", "search.list", "Проверка результатов поиска"],
            ["Search", "Строка станции", "station.row.<id>", "Выбор конкретной станции"],
        ],
        [3.0, 4.0, 5.5, 4.5],
    )


def section_storage(r):
    r.heading("2.5 Организация локального хранения данных", 2)
    r.bodies(
        [
            "Локальное хранилище построено на SQLite3 и содержит только пользовательские данные. Файл metro.sqlite создаётся в Library/Application Support/SwiftMetro внутри sandbox. Каталог формируется через FileManager при первой инициализации.",
            "MetroDatabase является тонкой Swift-обёрткой над C API. Класс открывает соединение в init, выполняет migrate и закрывает sqlite3 handle в deinit. Ошибки открытия, подготовки и выполнения преобразуются в MetroDatabaseError с локализованным описанием.",
            "Схема состоит из таблиц profile и favorite_routes. Отсутствие внешних ключей между ними соответствует предметной модели: профиль единственный, а сохранённый маршрут содержит идентификаторы справочника, который поставляется отдельно в JSON.",
        ]
    )
    r.body(
        "Логическая структура локального хранилища и состав его таблиц представлены на рисунке 2.18."
    )
    r.figure_image(ASSETS / "sqlite_schema.png", "Структура локальной базы данных приложения")
    r.heading("2.5.1 Использование SQLite в приложении", 3)
    r.bodies(
        [
            "Метод migrate вызывается сразу после sqlite3_open и использует CREATE TABLE IF NOT EXISTS. Поэтому первая и повторная инициализация одинаково безопасны. Текущая миграция создаёт только отсутствующие объекты и не изменяет существующие столбцы.",
            "Каждый запрос проходит через prepare, bind и step. sqlite3_prepare_v2 компилирует выражение, bindText или sqlite3_bind_int и sqlite3_bind_double передают параметры, sqlite3_step выполняет оператор. Конструкция defer гарантирует sqlite3_finalize для подготовленного выражения даже при возникновении ошибки.",
            "Для строк используется режим SQLITE_TRANSIENT, поэтому SQLite копирует переданный буфер и не зависит от времени жизни Swift String. Текст последней ошибки считывается функцией sqlite3_errmsg и включается в MetroDatabaseError.",
            "Сброс состояния для интерфейсного тестирования реализован удалением каталога SwiftMetro. Он активируется аргументом запуска, после чего следующая инициализация создаёт базу заново. Такой механизм обеспечивает воспроизводимый первый запуск и не требует скрытой служебной команды в пользовательском интерфейсе.",
            "Для небольшого объёма данных операции хранения выполняются быстро и вызываются редко. При дальнейшем расширении истории и добавлении аналитики работу с SQLite целесообразно перенести в actor либо выделенную последовательную очередь, чтобы исключить длительную блокировку главного потока.",
            "Важным свойством является контролируемая деградация. Если база не открывается, ссылка database устанавливается в nil, storageError получает описание, а справочник и маршрутизация продолжают работать в памяти. Пользователь временно теряет возможность сохранения, но не основную функцию построения пути.",
        ]
    )
    r.body(
        "Перечень операций MetroDatabase, соответствующих им SQL-выражений и возвращаемых результатов приведён в таблице 2.14."
    )
    r.table_data(
        "Операции MetroDatabase",
        ["Метод", "SQL-операция", "Результат"],
        [
            ["migrate", "CREATE TABLE IF NOT EXISTS", "Подготовленная схема"],
            ["loadProfile", "SELECT ... WHERE id = 1", "UserProfile?"],
            ["saveProfile", "INSERT ... ON CONFLICT DO UPDATE", "Актуальная единственная запись"],
            ["loadFavorites", "SELECT ... ORDER BY created_at DESC", "[FavoriteRoute]"],
            ["saveFavorite", "INSERT OR REPLACE", "Добавленная или заменённая запись"],
            ["deleteFavorite", "DELETE ... WHERE id = ?", "Удаление по идентификатору"],
            ["resetPersistentStore", "Удаление каталога Application Support/SwiftMetro", "Чистое состояние следующего запуска"],
        ],
        [4.0, 7.5, 5.5],
    )
    r.heading("2.5.2 Хранение пользовательского профиля", 3)
    r.bodies(
        [
            "Таблица profile рассчитана на одну запись. Поле id имеет ограничение CHECK(id = 1), что исключает появление нескольких конкурирующих профилей. accessibility_class хранит rawValue перечисления, completed_onboarding — целое 0 или 1.",
            "AccessibilityWeights сериализуется JSONEncoder в строку weights_json. Такой подход позволяет сохранить восемь коэффициентов без создания большого числа столбцов и остаётся совместимым с Codable. При чтении строка превращается в Data и декодируется JSONDecoder.",
            "saveProfile использует INSERT ... ON CONFLICT(id) DO UPDATE. Одна команда покрывает первичное создание и последующие изменения режима. Все текстовые значения передаются через sqlite3_bind_text, а флаг — через sqlite3_bind_int, поэтому запрос не собирается конкатенацией пользовательской строки.",
            "loadProfile выполняет SELECT ... WHERE id = 1 LIMIT 1. Если строка отсутствует, возвращается nil и RootView открывает первичную настройку. Если accessibility_class не соответствует известному значению перечисления, метод также возвращает nil, что исключает использование некорректного профиля.",
            "Текущая схема не содержит версии пользовательских весов. При изменении состава AccessibilityWeights старый JSON может перестать декодироваться. Для развития проекта рекомендуется добавить schema_version или миграцию JSON с default-значениями новых полей.",
        ]
    )
    r.body(
        "SQL-выражение первоначального создания таблицы profile приведено в листинге 2.3. Назначение полей и установленные для них ограничения представлены в таблице 2.15."
    )
    r.code(
        "Создание таблицы profile",
        """CREATE TABLE IF NOT EXISTS profile(
    id INTEGER PRIMARY KEY CHECK(id = 1),
    accessibility_class TEXT NOT NULL,
    weights_json TEXT NOT NULL,
    completed_onboarding INTEGER NOT NULL
);""",
    )
    r.table_data(
        "Структура таблицы profile",
        ["Поле", "Тип SQLite", "Ограничение", "Содержание"],
        [
            ["id", "INTEGER", "PRIMARY KEY, CHECK(id = 1)", "Фиксированный ключ единственного профиля"],
            ["accessibility_class", "TEXT", "NOT NULL", "Raw value перечисления AccessibilityClass"],
            ["weights_json", "TEXT", "NOT NULL", "JSON-объект AccessibilityWeights"],
            ["completed_onboarding", "INTEGER", "NOT NULL", "0 — настройка не завершена, 1 — завершена"],
        ],
        [4.0, 3.4, 5.0, 5.6],
    )
    r.heading("2.5.3 Хранение избранных маршрутов", 3)
    r.bodies(
        [
            "FavoriteRoute содержит UUID-строку, идентификаторы начальной и конечной станции, заголовок и дату. Дата сохраняется как количество секунд Unix epoch в REAL, что позволяет сортировать записи стандартным ORDER BY created_at DESC.",
            "saveFavorite использует INSERT OR REPLACE. Поскольку обычное сохранение создаёт новый UUID, запись добавляется; повтор с тем же id заменяет предыдущую. После операции MetroAppStore заново вызывает loadFavorites, и пользовательский интерфейс получает фактический порядок записей базы.",
            "В таблице не хранится stationIds, steps или totalCost. Эти данные зависят от активного профиля и версии справочника, поэтому при открытии FavoriteRoute маршрут строится заново. Это предотвращает ситуацию, когда пользователь сменил режим, а избранное продолжает показывать старую оценку.",
            "Связь со справочником является логической, а не SQL-внешним ключом. openFavorite использует repository.station(id:) и отбрасывает отсутствующие или неподдерживаемые станции. Если справочник существенно изменится, интерфейс может вывести сохранённый title, но маршрут не будет построен до выбора актуальной точки.",
            "deleteFavorite подготавливает параметризованный запрос DELETE WHERE id = ?. После успешного удаления MetroAppStore обновляет массив. Ошибка сохраняется в storageError и может быть диагностирована без потери остальных данных.",
        ]
    )
    r.body(
        "Команда создания таблицы favorite_routes представлена в листинге 2.4, а структура хранимой записи избранного маршрута приведена в таблице 2.16."
    )
    r.code(
        "Создание таблицы favorite_routes",
        """CREATE TABLE IF NOT EXISTS favorite_routes(
    id TEXT PRIMARY KEY,
    from_station_id TEXT NOT NULL,
    to_station_id TEXT NOT NULL,
    title TEXT NOT NULL,
    created_at REAL NOT NULL
);""",
    )
    r.table_data(
        "Структура таблицы favorite_routes",
        ["Поле", "Тип SQLite", "Ограничение", "Содержание"],
        [
            ["id", "TEXT", "PRIMARY KEY", "UUID сохранённого направления"],
            ["from_station_id", "TEXT", "NOT NULL", "Идентификатор станции отправления"],
            ["to_station_id", "TEXT", "NOT NULL", "Идентификатор станции назначения"],
            ["title", "TEXT", "NOT NULL", "Резервное человекочитаемое название"],
            ["created_at", "REAL", "NOT NULL", "Дата создания в Unix epoch"],
        ],
        [4.0, 3.4, 4.2, 6.4],
    )


def section_testing(r):
    r.heading("2.6 Тестирование приложения", 2)
    r.bodies(
        [
            "Проверка Accessibility Metro проводилась на уровне сборки, пользовательских сценариев, интерфейсных состояний, параметров доступности и аналитического контроля маршрутов. Проект успешно собран командой xcodebuild для iOS Simulator SDK 26.4 с временным переопределением минимальной версии операционной системы; исходное значение проекта соответствует iOS 26.5.",
            "Приложение запускалось на симуляторе iPhone 14 Pro. Для воспроизводимых иллюстраций использовались специальные состояния запуска, не входящие в рабочий проект: первый запуск, поиск, демонстрационный маршрут, карточка станции, избранные маршруты и профиль. Полученные снимки подтверждают, что основные композиции SwiftUI отображаются и работают с фактическим справочником.",
            "На момент подготовки отчёта Xcode-проект содержит одну цель сборки приложения и не содержит отдельных целей XCTest или XCUITest. Поэтому ниже разграничиваются фактически выполненные ручные и аналитические проверки и рекомендуемые автоматизированные тесты. Такая фиксация предотвращает необоснованное утверждение о наличии тестового покрытия, которого в структуре проекта пока нет.",
            "Маршрутные проверки выполнены на графе, воспроизводящем логику HHMetroSeedProvider и RouteEngine: 281 поддерживаемая станция и 684 направленные связи. Сравнивались достижимость, число станций, пересадки, профильная стоимость и различие путей.",
        ]
    )
    r.body(
        "Использованные уровни проверки и их взаимосвязь представлены на рисунке 2.19. Параметры программной и аппаратной среды контрольного запуска приведены в таблице 2.17."
    )
    r.figure_image(ASSETS / "test_strategy.png", "Уровни проверки приложения Accessibility Metro")
    r.table_data(
        "Среда выполнения контрольной проверки",
        ["Параметр", "Значение"],
        [
            ["Платформа проекта", "Нативное iOS-приложение SwiftUI"],
            ["Язык", "Swift 6.0"],
            ["Симулятор", "iPhone 14 Pro, iOS 26.4"],
            ["Сборка", "xcodebuild, Debug, iphonesimulator SDK 26.4"],
            ["Минимальная версия iOS", "iOS 26.5; для проверки переопределена на 26.4 без изменения проекта"],
            ["Справочник", "metro.ru.json: Москва, 21 линия, 452 записи станций"],
            ["Цели автоматизированного тестирования", "Отсутствуют в текущем .xcodeproj"],
        ],
        [5.4, 11.6],
    )
    r.heading("2.6.1 Функциональное тестирование", 3)
    r.bodies(
        [
            "Функциональное тестирование охватывает завершённые пользовательские действия, а не отдельные элементы реализации. Базовый сценарий начинается с чистого SQLite-хранилища, включает выбор профиля, переход к карте, выбор двух станций, получение маршрута, сохранение и повторное открытие из избранного.",
            "Первый запуск проверен с аргументом сброса состояния. RootView отобразил OnboardingView, по умолчанию выделился режим ограниченной мобильности, кнопка «Начать» была доступна. После сохранения профиля приложение перешло к MainMetroView.",
            "Поиск проверен запросом «Парк». В модальном представлении появились станции нескольких линий с корректными цветными маркерами и кнопками назначения. Это подтверждает загрузку JSON, работу фильтра поддерживаемых линий, нормализацию и формирование StationSearchItem.",
            "Маршрут «Комсомольская — Парк культуры» построен и показан на карте. Для limitedMobility получена последовательность из восьми станций без пересадки по Сокольнической линии. Нижняя панель отобразила число станций и позволила открыть сводку.",
            "Сценарий избранного проверен на сохранённой записи: карточка показала восстановленные названия станций и дату, а вкладка сохранила структуру пустого/непустого состояния. SQL-операции дополнительно проверяются параметризованной структурой кода.",
            "Негативные сценарии предусмотрены самим RouteEngine: неизвестный идентификатор, неподдерживаемая линия, совпадающие станции и отсутствие пути. Для них возвращается MetroRouteResult.empty либо специальный успешный результат, поэтому UI не должен обрабатывать исключение.",
        ]
    )
    r.body(
        "Ожидаемые и фактические результаты выполнения основных пользовательских сценариев приведены в таблице 2.18."
    )
    r.table_data(
        "Результаты функциональных сценариев",
        ["№", "Сценарий", "Ожидаемый результат", "Фактический результат"],
        [
            ["1", "Чистый запуск", "Открыта первичная настройка", "Соответствует"],
            ["2", "Выбор limitedMobility", "Профиль сохранён, открыт главный экран", "Соответствует"],
            ["3", "Поиск «Парк»", "Показаны релевантные поддерживаемые станции", "Соответствует"],
            ["4", "Выбор двух станций", "Маршрут строится автоматически", "Соответствует"],
            ["5", "Обмен from/to", "Точки меняются, маршрут перестраивается", "Реализовано методом swapStations"],
            ["6", "Сохранение маршрута", "Запись появляется в избранном", "Соответствует структуре SQLite и экрану"],
            ["7", "Удаление избранного", "Запись удалена после swipe action", "Реализовано deleteFavorite"],
            ["8", "Смена профиля", "Активный маршрут пересчитывается", "Реализовано saveProfile → rebuildRoute"],
            ["9", "Одинаковые станции", "Нулевая стоимость и сообщение", "Обработано RouteEngine"],
            ["10", "Ошибка базы", "Основная функция продолжает работу", "Предусмотрена деградация через storageError"],
        ],
        [1.0, 5.0, 6.2, 4.8],
        font_size=10.5,
    )
    r.heading("2.6.2 Тестирование пользовательского интерфейса", 3)
    r.bodies(
        [
            "Интерфейс проверялся при портретной ориентации iPhone 14 Pro. Все семь контрольных состояний отображаются без наложения системной строки состояния и нижнего индикатора. TabView сохраняет доступ к основным разделам, а модальное представление не заменяет контекст карты.",
            "Тексты длинных станций используют lineLimit и minimumScaleFactor. В поисковых строках кнопки «От» и «До» сохраняют минимальный размер, а цветовой маркер линии остаётся видимым. Onboarding ограничивает ширину и использует вертикальный Spacer, поэтому основная кнопка располагается в нижней части экрана.",
            "Карта является наиболее насыщенным экраном. Фоновая PDF-схема сохраняет детализацию при масштабировании, а панели используют полупрозрачный материал. Активный маршрут контрастирует с фоном благодаря двойной линии. Для уменьшения визуального шума подписи маркеров зависят от масштаба.",
            "Карточка станции открывается в среднем или расширенном состоянии. При средней высоте видны название, линия, признак пересадки, параметры и действия «Отсюда» и «Сюда». Остальные инструкции доступны посредством прокрутки, что соответствует ограниченной высоте модального представления.",
            "Стабильные идентификаторы доступности уже добавлены для основных действий. Следующим шагом должна стать отдельная цель XCUITest с тестами навигации, поиска, сохранения и смены профиля. Дополнительно целесообразно добавить снимочные проверки для нескольких размеров текста.",
        ]
    )
    r.body(
        "Контрольные состояния интерфейса и критерии их визуальной проверки представлены в таблице 2.19."
    )
    r.table_data(
        "Матрица проверки пользовательского интерфейса",
        ["Объект", "Проверка", "Наблюдение / критерий"],
        [
            ["Onboarding", "Читаемость четырёх режимов", "Название, пояснение и состояние выбора различимы"],
            ["TabView", "Доступность основных разделов", "Карта, избранное и профиль доступны одним нажатием"],
            ["SearchScreen", "Длинные названия и действия", "Строка не перекрывает кнопки, применяется масштабирование текста"],
            ["MetroMapView", "Жесты и подсветка", "Drag, zoom и tap разделены; маршрут контрастен"],
            ["StationDetails", "Средняя и расширенная высота", "Основные действия видны, подробности прокручиваются"],
            ["Favorites", "Пустое и непустое состояние", "Есть ContentUnavailableView и карточки"],
            ["Profile", "Переключение режима", "Выбранная строка отмечена, факторы обновляются"],
        ],
        [3.6, 5.2, 8.2],
    )
    r.heading("2.6.3 Проверка учета параметров доступности", 3)
    r.bodies(
        [
            "Цель проверки состоит в подтверждении того, что выбранный профиль действительно участвует в вычислении стоимости, а не используется только для изменения текста интерфейса. Для этого одинаковые пары станций рассчитывались с наборами AccessibilityWeights для слабовидящего пользователя, пользователя на кресле-коляске, пассажира с ограниченной мобильностью и пользователя без ограничений.",
            "Профильные коэффициенты проверены сравнением стоимости одинакового пути. Для маршрута «Комсомольская — Парк культуры» геометрия для трёх ограниченных профилей совпадает, но стоимость различается: 13,73 для слабовидящего, 38,28 для пользователя на кресле-коляске и 25,61 для ограниченной мобильности. Это подтверждает применение разных AccessibilityWeights.",
            "Более длинный маршрут «Новокосино — Сухаревская» демонстрирует изменение геометрии. Режим без ограничений использует 11 станций и две пересадки, режим коляски — 12 станций и одну пересадку. Алгоритм предпочитает более длинную последовательность, если профильная оценка пересадочного узла ниже.",
            "StationDetailsView формирует отдельные инструкции для каждого класса. Проверка кода подтверждает, что слабовидящий пользователь получает сообщения о тактильности, помощи и зазоре; пользователь на коляске — о лифте, широком проходе и лестницах; ограниченная мобильность — об эскалаторе, лифте и количестве ступеней.",
            "Дополнительно проверено влияние отдельных признаков. Положительные веса лестниц, сложности пересадки и зазора увеличивают stationCost, а отрицательные веса лифта, широкого прохода, тактильной навигации и помощи персонала уменьшают её для соответствующего профиля. Ограничение max(0,1; cost) сохраняет положительность всех рёбер.",
            "Проверка показала, что механизм персонализации работает в соответствии с заданной математической моделью. Вместе с тем достоверность результата ограничена синтетическим происхождением StationAccessibility. Поэтому выполненная проверка подтверждает программную реализацию учёта параметров, но не заменяет валидацию реальных характеристик станций.",
        ]
    )
    r.body(
        "Результаты проверки влияния отдельных параметров доступности на расчёт маршрута сведены в таблицу 2.20."
    )
    r.table_data(
        "Результаты проверки учета параметров доступности",
        ["Проверяемое свойство", "Способ проверки", "Результат", "Вывод"],
        [
            ["Различие стоимости", "Одна пара станций, разные профили", "Значения totalCost различаются", "Весовые коэффициенты участвуют в расчёте"],
            ["Изменение геометрии", "Маршрут «Новокосино — Сухаревская»", "Для профилей получены разные пути", "Оптимизируется не только число станций"],
            ["Учет лестниц", "Положительные stairs и stairsScore", "Стоимость увеличивается", "Сложные лестничные участки штрафуются"],
            ["Учет полезной инфраструктуры", "Отрицательные elevator, wideGate и tactileNavigation", "Стоимость уменьшается", "Наличие инфраструктуры влияет на выбор"],
            ["Профильные инструкции", "Сравнение stationInstruction", "Тексты различаются по классам", "Результат объясняется пользователю"],
            ["Положительность рёбер", "Проверка нижней границы stationCost", "Минимум равен 0,1", "Алгоритм Дейкстры применим"],
            ["Достоверность признаков", "Анализ makeAccessibility", "Используются демонстрационные значения", "Требуется официальный источник данных"],
        ],
        [4.1, 5.4, 3.2, 5.3],
        font_size=10.5,
    )
    r.heading("2.6.4 Оценка корректности построения маршрутов", 3)
    r.bodies(
        [
            "Корректность маршрута оценивалась по четырём условиям: начальная и конечная станции совпадают с запросом; каждая соседняя пара stationIds соединена ребром; transfersCount равен числу transfer-рёбер; totalCost совпадает с суммой edgeCost. Восстановление previousEdge гарантирует связность, если конечная вершина достигнута.",
            "На маршруте «Комсомольская — Парк культуры» limitedMobility получено восемь станций: Комсомольская, Красные ворота, Чистые пруды, Лубянка, Охотный ряд, Библиотека им. Ленина, Кропоткинская, Парк культуры. Все пары являются соседними станциями Сокольнической линии, число пересадок равно нулю.",
            "На маршруте «Медведково — Новокосино» профили выбирают разные варианты. Слабовидящий и noProblem используют 17 станций и две пересадки; wheelchair и limitedMobility — 20 станций и одну пересадку. Это демонстрирует, что алгоритм действительно минимизирует заданную стоимость, а не только число рёбер.",
            "При этом математическая корректность относительно текущей функции стоимости не означает оптимальность для реального пассажира. Низкий baseCost пересадки приводит к неестественным вариантам noProblem, а синтетические характеристики станций ограничивают достоверность. Поэтому результаты прототипа следует оценивать как подтверждение архитектуры и алгоритма, а не как готовую навигационную рекомендацию.",
            "Для промышленной валидации требуется эталонный набор маршрутов, составленный специалистами по доступности, и комплект автоматических регрессионных тестов. Для каждой пары должны храниться допустимые варианты пути, максимальное число пересадок и ожидаемые свойства инфраструктуры. Изменение справочника или коэффициентов тогда не сможет незаметно ухудшить результат.",
            "Дополнительно целесообразно измерять время выполнения на серии всех пар станций. Текущая реализация с queue.min достаточна для 281 вершины, но тест производительности должен зафиксировать медиану, 95-й процентиль и максимальное время на реальном устройстве.",
        ]
    )
    r.body(
        "Полученные для контрольных направлений значения количества станций, пересадок и профильной стоимости приведены в таблице 2.21."
    )
    r.table_data(
        "Контрольные результаты маршрутизации",
        ["Маршрут / профиль", "Станций", "Пересадки", "Стоимость", "Оценка"],
        [
            ["Комсомольская — Парк культуры / слабовидящий", "8", "0", "13,73", "Связный прямой путь"],
            ["Комсомольская — Парк культуры / коляска", "8", "0", "38,28", "Та же геометрия, больший штраф"],
            ["Комсомольская — Парк культуры / limitedMobility", "8", "0", "25,61", "Отображён в контрольном запуске"],
            ["Парк Победы — Театральная / слабовидящий", "6", "1", "15,29", "Одна логичная пересадка"],
            ["Парк Победы — Театральная / noProblem", "8", "4", "4,25", "Формально минимально, практически требует калибровки"],
            ["Новокосино — Сухаревская / noProblem", "11", "2", "8,74", "Один вариант пути"],
            ["Новокосино — Сухаревская / коляска", "12", "1", "86,03", "Путь изменён профилем"],
            ["Медведково — Новокосино / коляска", "20", "1", "117,34", "Длиннее, но с меньшим числом пересадок"],
        ],
        [7.2, 2.2, 2.4, 2.5, 5.7],
        font_size=10.3,
    )
    r.note(
        "Итог тестирования",
        "Архитектурная цепочка «локальный справочник → поиск → граф → профильная стоимость → SwiftUI» работает и воспроизводится в симуляторе. Основные сценарии отображаются корректно. Перед практическим применением обязательны три доработки: проверенный набор данных о доступности, базовый штраф за пересадку и отдельные цели XCTest и XCUITest.",
        LIGHT_GREEN,
    )
    r.bodies(
        [
            "Таким образом, разработанное решение выполняет поставленную задачу на уровне функционального прототипа. Приложение автономно загружает сеть метро, позволяет выбрать профиль и станции, строит маршрут минимальной заданной сложности, показывает его на карте и сохраняет избранные направления.",
            "Выбранная архитектура допускает дальнейшее развитие без переработки пользовательского слоя. Приоритетная очередь может заменить текущий выбор минимума внутри RouteEngine; официальный источник сведений о доступности — заменить makeAccessibility; схема SQLite — получить версионированные миграции; цели автоматизированного тестирования — использовать существующие AccessibilityID.",
            "Главный результат главы состоит в формировании связного программного решения, где персонализация не добавлена поверх обычного маршрута постфактум, а включена непосредственно в весовую функцию графа. Это делает влияние потребностей пользователя измеримым, объяснимым и доступным для последующей калибровки.",
        ]
    )


def build_document():
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    build_diagrams()
    required_screens = [
        "01_onboarding.png",
        "02_map.png",
        "03_search.png",
        "04_route.png",
        "05_station.png",
        "06_favorites.png",
        "07_profile.png",
    ]
    missing = [name for name in required_screens if not (SCREENSHOTS / name).exists()]
    if missing:
        raise FileNotFoundError(f"Missing screenshots: {missing}")

    doc = Document()
    configure_document(doc)
    report = ReportBuilder(doc)
    section_intro(report)
    section_architecture(report)
    section_data(report)
    section_logic(report)
    section_ui(report)
    section_storage(report)
    section_testing(report)
    doc.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    print(build_document())
