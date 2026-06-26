from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT_DIR = Path(__file__).resolve().parent
DOCX_PATH = OUT_DIR / "Диалог_алгоритм_расчета_маршрута.docx"
FLOWCHART_PATH = OUT_DIR / "route_algorithm_flowchart.png"


BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
MUTED = RGBColor(90, 90, 90)
LIGHT_BLUE = "E8EEF5"
LIGHT_GRAY = "F2F4F7"


def find_font(size: int, bold: bool = False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Helvetica Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Helvetica.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width or not current:
            current = test
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_flowchart():
    width, height = 1900, 2500
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title_font = find_font(42, bold=True)
    node_font = find_font(25)
    small_font = find_font(22)

    draw.text((80, 60), "Алгоритм расчёта маршрута между станциями", fill="#0B2545", font=title_font)
    draw.text(
        (80, 120),
        "Станции рассматриваются как вершины графа, перегоны и пересадки — как рёбра с весом.",
        fill="#555555",
        font=small_font,
    )

    nodes = [
        ("1", "Выбор начальной и конечной станции"),
        ("2", "Проверка существования станций"),
        ("3", "Проверка: станции относятся к обычному метро"),
        ("4", "Формирование графа: станции, перегоны, пересадки"),
        ("5", "Расчёт стоимости доступности для профиля пользователя"),
        ("6", "Расчёт веса каждого перехода"),
        ("7", "Запуск алгоритма Дейкстры"),
        ("8", "Выбор станции с минимальной текущей стоимостью"),
        ("9", "Обновление расстояний до соседних станций"),
        ("10", "Достижение конечной станции"),
        ("11", "Восстановление пути через previous и previousEdge"),
        ("12", "Формирование шагов маршрута для интерфейса"),
        ("13", "Возврат результата: стоимость, станции, пересадки, шаги"),
    ]

    x = 250
    y = 220
    box_w = 1400
    box_h = 115
    gap = 55
    radius = 20

    for i, (num, text) in enumerate(nodes):
        top = y + i * (box_h + gap)
        fill = "#E8EEF5" if i not in (1, 2, 4, 8) else "#F2F4F7"
        outline = "#2E74B5"
        draw.rounded_rectangle((x, top, x + box_w, top + box_h), radius=radius, fill=fill, outline=outline, width=4)
        draw.ellipse((x + 28, top + 30, x + 82, top + 84), fill="#2E74B5")
        num_bbox = draw.textbbox((0, 0), num, font=small_font)
        draw.text(
            (x + 55 - (num_bbox[2] - num_bbox[0]) / 2, top + 57 - (num_bbox[3] - num_bbox[1]) / 2 - 2),
            num,
            fill="white",
            font=small_font,
        )
        lines = wrap_text(draw, text, node_font, box_w - 170)
        text_y = top + 32 if len(lines) == 1 else top + 20
        for line in lines:
            draw.text((x + 120, text_y), line, fill="#0B2545", font=node_font)
            text_y += 32

        if i < len(nodes) - 1:
            cx = x + box_w / 2
            arrow_top = top + box_h + 8
            arrow_bottom = top + box_h + gap - 8
            draw.line((cx, arrow_top, cx, arrow_bottom), fill="#2E74B5", width=5)
            draw.polygon(
                [(cx - 14, arrow_bottom - 2), (cx + 14, arrow_bottom - 2), (cx, arrow_bottom + 24)],
                fill="#2E74B5",
            )

    image.save(FLOWCHART_PATH)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_border(cell, color="DADCE0"):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    mar = tc_pr.first_child_found_in("w:tcMar")
    if mar is None:
        mar = OxmlElement("w:tcMar")
        tc_pr.append(mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_width(table, widths):
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    grid = tbl.tblGrid
    if grid is None:
        grid = OxmlElement("w:tblGrid")
        tbl.append(grid)
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = Pt(widths[idx] / 20)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(widths[idx]))
            tc_w.set(qn("w:type"), "dxa")
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_border(cell)
            set_cell_margins(cell)


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    r_pr.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.append(underline)
    run.append(r_pr)
    t = OxmlElement("w:t")
    t.text = text
    run.append(t)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def apply_run_style(run, size=None, bold=False, italic=False, color=None, font="Calibri"):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    if size:
        run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color


def add_title(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("Диалог о расчёте маршрута в Accessibility Metro")
    apply_run_style(run, size=22, bold=True, color=RGBColor(11, 37, 69))

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(14)
    run = p.add_run("Полный конспект беседы: объяснение алгоритма, схема и пошаговое описание после построения маршрута.")
    apply_run_style(run, size=11, color=MUTED)


def add_callout(doc, title, body):
    table = doc.add_table(rows=1, cols=1)
    set_table_width(table, [9360])
    cell = table.cell(0, 0)
    set_cell_shading(cell, LIGHT_BLUE)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(title)
    apply_run_style(r, bold=True, color=DARK_BLUE)
    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(body)
    apply_run_style(r, size=10.5)
    doc.add_paragraph()


def add_code_block(doc, text):
    for line in text.strip("\n").splitlines():
        p = doc.add_paragraph(style="CodeBlock")
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(line)
        apply_run_style(run, size=9.5, font="Courier New")
    doc.add_paragraph()


def add_role_heading(doc, role, text):
    table = doc.add_table(rows=1, cols=2)
    set_table_width(table, [1800, 7560])
    for cell in table.row_cells(0):
        set_cell_margins(cell, top=100, bottom=100, start=120, end=120)
    left, right = table.row_cells(0)
    set_cell_shading(left, LIGHT_BLUE if role == "Ассистент" else LIGHT_GRAY)
    set_cell_shading(right, "FFFFFF")
    left.paragraphs[0].add_run(role).bold = True
    right.paragraphs[0].add_run(text)
    doc.add_paragraph()


def add_numbered_steps(doc, steps):
    for step in steps:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(4)
        p.add_run(step)


def build_doc():
    draw_flowchart()
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10

    for style_name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)

    if "CodeBlock" not in [s.name for s in styles]:
        code = styles.add_style("CodeBlock", 1)
    else:
        code = styles["CodeBlock"]
    code.font.name = "Courier New"
    code._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
    code.font.size = Pt(9.5)
    code.paragraph_format.left_indent = Inches(0.2)
    code.paragraph_format.space_after = Pt(0)

    add_title(doc)
    add_callout(
        doc,
        "Смысл документа",
        "Документ фиксирует весь содержательный диалог: сначала пользователь просит объяснить расчёт маршрута, затем просит нарисовать алгоритм и описать его после построения. В конце этот материал собран в DOCX.",
    )

    doc.add_heading("1. Исходный диалог", level=1)
    add_role_heading(doc, "Пользователь", "Опиши поэтапно и полностью как рассчитывается марштур от точки одной станции к другой с примерами, пиши развернуто и полностью")
    add_role_heading(doc, "Ассистент", "Ответ был построен по коду проекта: маршрут рассчитывается как поиск минимальной стоимости в графе метро, а не как геометрическое расстояние между точками на карте.")

    doc.add_heading("1.1. Развёрнутое объяснение расчёта маршрута", level=2)
    paragraphs = [
        "В проекте маршрут рассчитывается как поиск минимальной стоимости в графе метро. Станции являются вершинами графа, а перегоны и пересадки — рёбрами. Итоговый маршрут выбирается не по кратчайшему расстоянию на схеме, а по минимальной сложности для выбранного профиля пользователя.",
        "Координаты станции x/y используются преимущественно для отображения на карте. На выбор маршрута они напрямую не влияют. Решение принимает модуль RouteEngine, который получает начальную станцию, конечную станцию и активный профиль доступности.",
        "Сначала алгоритм проверяет, что обе станции существуют в справочнике MetroRepository. Если одна из них не найдена, возвращается результат «Станция не найдена». Затем проверяется, что станции относятся к обычным линиям метро, потому что МЦК и МЦД в текущей логике исключены из маршрутизации.",
        "Если начальная и конечная станции совпадают, алгоритм сразу возвращает маршрут из одной станции: стоимость равна нулю, количество пересадок равно нулю, количество станций равно единице.",
        "Если станции разные, приложение берёт все станции обычного метро и создаёт для них таблицу расстояний. Для начальной станции расстояние равно 0, для всех остальных — бесконечности. Дополнительно создаются структуры previous и previousEdge, которые нужны для восстановления найденного пути.",
        "Каждая обычная связь между соседними станциями имеет базовую стоимость 1.0. Пересадка между линиями имеет базовую стоимость 0.2. Однако финальная стоимость перехода зависит не только от базового значения, но и от доступности станции назначения.",
        "Профиль пользователя задаёт веса признаков доступности. Для колясочника лестницы дают большой штраф, лифт и широкий турникет уменьшают стоимость. Для слабовидящего важнее тактильная навигация, помощь персонала и зазор между платформой и поездом. Для пользователя с ограниченной мобильностью важны лифт, эскалатор и количество ступеней.",
        "Стоимость станции рассчитывается как сумма штрафов и бонусов за признаки: лестницы, эскалатор, лифт, тактильная навигация, широкий турникет, помощь персонала, сложность пересадки и зазор платформы. Минимальное значение ограничено числом 0.1, чтобы веса рёбер оставались положительными.",
        "Стоимость обычного перегона считается по формуле: 1.0 + stationCost(станция назначения) * 0.18. Стоимость пересадки считается по формуле: 0.2 + stationCost(станция назначения). Поэтому при пересадке доступность станции влияет на маршрут значительно сильнее.",
        "После этого запускается алгоритм Дейкстры. Он каждый раз выбирает необработанную станцию с минимальной текущей стоимостью, просматривает её соседей и обновляет стоимость пути, если найден более дешёвый вариант.",
        "Когда конечная станция достигнута, алгоритм останавливается. Затем путь восстанавливается с конца к началу через previous и previousEdge, разворачивается в правильный порядок и передаётся в форматирование.",
        "На этапе форматирования маршрут превращается в понятные шаги: старт, поездка по линии, пересадка при необходимости и финиш. Подряд идущие станции одной линии объединяются в один шаг, чтобы интерфейс не показывал каждую пару станций отдельно.",
    ]
    for paragraph in paragraphs:
        doc.add_paragraph(paragraph)

    doc.add_heading("1.2. Примеры из диалога", level=2)
    add_code_block(
        doc,
        """
Комсомольская — Парк культуры / limitedMobility
Станции: Комсомольская, Красные ворота, Чистые пруды, Лубянка,
Охотный ряд, Библиотека им. Ленина, Кропоткинская, Парк культуры
Итог: 8 станций, 0 пересадок, стоимость 25.61

Комсомольская — Парк культуры
Слабовидящий: 13.73
Колясочник: 38.28
Тяжело передвигаюсь: 25.61

Новокосино — Сухаревская
Без ограничений: 11 станций, 2 пересадки, стоимость 8.74
Колясочник: 12 станций, 1 пересадка, стоимость 86.03
""",
    )

    add_role_heading(doc, "Пользователь", "нарисуй понятный алгоритм расчета маршрута, полностью поэтапно опиши его после построения")
    add_role_heading(doc, "Ассистент", "Ответ был преобразован в схему алгоритма и подробный список этапов: от выбора станций до возврата MetroRouteResult.")

    doc.add_heading("2. Понятный алгоритм расчёта маршрута", level=1)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(FLOWCHART_PATH), width=Inches(6.25))
    cap = doc.add_paragraph("Рисунок 1 — Последовательность расчёта маршрута между станциями")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.runs[0].italic = True
    cap.runs[0].font.color.rgb = MUTED

    doc.add_heading("2.1. Этапы после запуска построения", level=2)
    steps = [
        "Пользователь выбирает начальную и конечную станции.",
        "MetroAppStore вызывает RouteEngine.buildRoute и передаёт id начальной станции, id конечной станции и активный профиль пользователя.",
        "Алгоритм проверяет, существуют ли обе станции в справочнике.",
        "Если станция не найдена, возвращается результат «Станция не найдена».",
        "Проверяется, что обе станции относятся к обычным линиям метро.",
        "Если выбранная станция относится к неподдерживаемому типу линии, возвращается сообщение «Маршрут строится только по линиям метро».",
        "Если начальная и конечная станции совпадают, возвращается маршрут из одной станции с нулевой стоимостью.",
        "Если станции разные, алгоритм берёт все станции обычного метро и рассматривает их как вершины графа.",
        "Связи между соседними станциями линии и пересадки между линиями рассматриваются как рёбра графа.",
        "Для каждой станции может быть рассчитана стоимость доступности с учётом профиля пользователя.",
        "Для обычного перегона используется формула 1.0 + stationCost * 0.18.",
        "Для пересадки используется формула 0.2 + stationCost.",
        "Создаётся таблица distance: начальная станция получает стоимость 0, остальные — бесконечность.",
        "Создаются таблицы previous и previousEdge для последующего восстановления маршрута.",
        "Создаётся очередь всех необработанных станций.",
        "Из очереди выбирается станция с минимальной текущей стоимостью.",
        "Если эта станция является конечной, поиск останавливается.",
        "Если это не конечная станция, алгоритм просматривает все связи из текущей станции.",
        "Для каждой соседней станции рассчитывается новая возможная стоимость пути.",
        "Если новая стоимость меньше уже сохранённой, обновляются distance, previous и previousEdge.",
        "Если новая стоимость больше или равна старой, сохранённый путь не меняется.",
        "После обработки всех соседей текущая станция удаляется из очереди.",
        "Цикл повторяется, пока не будет достигнута конечная станция или пока не закончатся доступные станции.",
        "Если конечная станция не получила предыдущего ребра, возвращается «Маршрут не найден».",
        "Если путь найден, алгоритм восстанавливает его с конца к началу через previousEdge.",
        "Полученный обратный список станций разворачивается в правильный порядок.",
        "Формируются шаги маршрута: старт, поездка по линии, пересадка, финиш.",
        "Подряд идущие станции одной линии объединяются в один шаг поездки.",
        "Количество пересадок считается по рёбрам, у которых isTransfer = true.",
        "Количество станций считается по длине итогового списка stationIds.",
        "Итоговая стоимость берётся из distance для конечной станции.",
        "Возвращается MetroRouteResult: доступность маршрута, сообщение, стоимость, пересадки, станции и шаги для интерфейса.",
    ]
    add_numbered_steps(doc, steps)

    doc.add_heading("2.2. Короткая итоговая формула", level=2)
    add_code_block(
        doc,
        """
totalCost = сумма стоимостей всех переходов маршрута

Обычный перегон:
edgeCost = 1.0 + stationCost(станция назначения) * 0.18

Пересадка:
edgeCost = 0.2 + stationCost(станция назначения)

stationCost зависит от профиля пользователя и признаков станции:
лестницы, эскалатор, лифт, тактильная навигация,
широкий турникет, помощь персонала, сложность пересадки,
зазор между поездом и платформой.
""",
    )

    doc.add_heading("3. Сводная таблица компонентов", level=1)
    table = doc.add_table(rows=1, cols=3)
    set_table_width(table, [2300, 3100, 3960])
    headers = ["Компонент", "Роль", "Что делает"]
    for i, text in enumerate(headers):
        cell = table.cell(0, i)
        set_cell_shading(cell, LIGHT_GRAY)
        p = cell.paragraphs[0]
        r = p.add_run(text)
        apply_run_style(r, bold=True, color=DARK_BLUE)
    rows = [
        ("MetroAppStore", "Состояние приложения", "Хранит выбранные станции и запускает пересчёт маршрута."),
        ("MetroRepository", "Справочник", "Даёт станции, линии, связи и поиск по станциям."),
        ("RouteEngine", "Ядро маршрутизации", "Запускает алгоритм Дейкстры и строит маршрут минимальной сложности."),
        ("AccessibilityInstructionEngine", "Оценка доступности", "Считает стоимость станции и формирует инструкции для пользователя."),
        ("MetroRouteResult", "Результат", "Возвращает стоимость, количество станций, пересадки и шаги маршрута."),
    ]
    for row in rows:
        cells = table.add_row().cells
        for idx, text in enumerate(row):
            cells[idx].text = text
            set_cell_margins(cells[idx])
            set_cell_border(cells[idx])

    doc.add_heading("4. Последний запрос пользователя", level=1)
    add_role_heading(doc, "Пользователь", "преврати весь наш диалог в docx файл")
    doc.add_paragraph("Этот DOCX-файл является результатом выполнения последнего запроса.")

    doc.add_heading("5. Файлы проекта, на которые опиралось объяснение", level=1)
    for label, path in [
        ("RouteEngine.swift", "/Users/annadaines/Desktop/IOS/AccesabilityMetro/metro/Core/RouteEngine.swift"),
        ("AccessibilityInstructionEngine.swift", "/Users/annadaines/Desktop/IOS/AccesabilityMetro/metro/Core/AccessibilityInstructionEngine.swift"),
        ("MetroRepository.swift", "/Users/annadaines/Desktop/IOS/AccesabilityMetro/metro/Core/MetroRepository.swift"),
        ("HHMetroSeedProvider.swift", "/Users/annadaines/Desktop/IOS/AccesabilityMetro/metro/Core/HHMetroSeedProvider.swift"),
    ]:
        p = doc.add_paragraph()
        p.add_run(f"{label}: ")
        p.add_run(path)

    doc.save(DOCX_PATH)
    return DOCX_PATH


if __name__ == "__main__":
    path = build_doc()
    print(path)
