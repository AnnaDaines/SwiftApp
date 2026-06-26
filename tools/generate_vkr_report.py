from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path("/Users/annadaines/Desktop/IOS/AccesabilityMetro")
OUTPUT_DIR = ROOT / "artifacts"
OUTPUT_DOCX = OUTPUT_DIR / "Отчет_Accessibility_Metro.docx"
ARCH_IMG = OUTPUT_DIR / "architecture_diagram.png"
MAP_PDF = ROOT / "metro/Assets.xcassets/MoscowMetroMap.imageset/moscow_metro_map_sb.pdf"


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "separate")
    fld_char3 = OxmlElement("w:t")
    fld_char3.text = "1"
    fld_char4 = OxmlElement("w:fldChar")
    fld_char4.set(qn("w:fldCharType"), "end")
    r_element = run._r
    r_element.append(fld_char1)
    r_element.append(instr_text)
    r_element.append(fld_char2)
    r_element.append(fld_char3)
    r_element.append(fld_char4)


def add_toc(paragraph):
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = ' TOC \\o "1-3" \\h \\z \\u '
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "separate")
    hint = OxmlElement("w:t")
    hint.text = "Обновите поле содержания в Word"
    fld_char3 = OxmlElement("w:fldChar")
    fld_char3.set(qn("w:fldCharType"), "end")
    r_element = run._r
    r_element.append(fld_char1)
    r_element.append(instr_text)
    r_element.append(fld_char2)
    r_element.append(hint)
    r_element.append(fld_char3)


def set_cell_text(cell, text: str, bold: bool = False, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    run = p.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(12)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def configure_document(doc: Document):
    section = doc.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(14)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.first_line_indent = Cm(1.25)
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for style_name, size in [("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 14)]:
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(size)
        style.font.bold = True
        style.paragraph_format.first_line_indent = 0
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)

    if "CaptionCustom" not in doc.styles:
        style = doc.styles.add_style("CaptionCustom", WD_STYLE_TYPE.PARAGRAPH)
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(12)
        style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        style.paragraph_format.first_line_indent = 0
        style.paragraph_format.space_before = Pt(3)
        style.paragraph_format.space_after = Pt(12)

    footer = section.footer
    footer_p = footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(footer_p)


def add_center_line(doc: Document, text: str, *, bold=False, size=14, upper=False, space_after=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = 0
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text.upper() if upper else text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    return p


def add_body_paragraph(doc: Document, text: str):
    p = doc.add_paragraph(text)
    p.style = doc.styles["Normal"]
    return p


def add_bulleted_paragraphs(doc: Document, items: Iterable[str]):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.style.font.name = "Times New Roman"
        p.paragraph_format.first_line_indent = 0
        p.paragraph_format.left_indent = Cm(1.25)
        r = p.add_run(item)
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        r.font.size = Pt(14)


def add_numbered_paragraphs(doc: Document, items: Iterable[str]):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.first_line_indent = 0
        p.paragraph_format.left_indent = Cm(1.25)
        r = p.add_run(item)
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        r.font.size = Pt(14)


def build_architecture_image(path: Path):
    width, height = 1800, 1120
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)

    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 36)
        block_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 24)
        small_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 20)
    except Exception:
        title_font = ImageFont.load_default()
        block_font = ImageFont.load_default()
        small_font = ImageFont.load_default()

    draw.text((width / 2 - 315, 24), "Архитектура приложения Accessibility Metro", fill="black", font=title_font)

    def box(x1, y1, x2, y2, title, subtitle, fill, outline):
        draw.rounded_rectangle((x1, y1, x2, y2), radius=22, fill=fill, outline=outline, width=4)
        draw.text((x1 + 24, y1 + 18), title, fill="black", font=block_font)
        draw.multiline_text((x1 + 24, y1 + 64), subtitle, fill=(35, 35, 35), font=small_font, spacing=6)

    def arrow(start, end, color=(100, 100, 100), width_px=5):
        draw.line((start, end), fill=color, width=width_px)
        angle = math.atan2(end[1] - start[1], end[0] - start[0])
        arrow_len = 18
        for delta in (math.pi / 7, -math.pi / 7):
            x = end[0] - arrow_len * math.cos(angle + delta)
            y = end[1] - arrow_len * math.sin(angle + delta)
            draw.line((end, (x, y)), fill=color, width=width_px)

    # Launch flow
    box(70, 110, 390, 270, "SwiftMetroApp", "Точка входа\nЗапуск приложения\nСоздание MetroAppStore", "#e9f2ff", "#3b82f6")
    box(500, 110, 870, 270, "MetroAppStore", "Общее состояние\nМаршрут и станции\nПрофиль и избранное", "#e9f2ff", "#3b82f6")
    box(980, 110, 1280, 270, "RootView", "Выбор сценария:\nonboarding или\nосновное приложение", "#fff4e6", "#f59e0b")
    box(1390, 90, 1730, 290, "SwiftUI UI", "Onboarding\nКарта и поиск\nИзбранное\nПрофиль\nЭкран станции", "#fff4e6", "#f59e0b")

    # Business logic and data layers
    box(70, 410, 430, 610, "RouteEngine", "Построение маршрута\nпо графу метро\nс учетом стоимости\nдоступности", "#ecfdf3", "#10b981")
    box(520, 410, 900, 610, "Accessibility Engine", "Весовые коэффициенты\nОценка станций\nТекстовые подсказки", "#ecfdf3", "#10b981")
    box(990, 410, 1350, 610, "Map Render Model", "Подготовка схемы\nстанций, линий,\nпереходов и маршрута", "#ecfdf3", "#10b981")
    box(1440, 410, 1730, 610, "Repository", "Станции\nЛинии\nСвязи\nПоиск", "#f5f3ff", "#8b5cf6")

    box(270, 745, 650, 925, "SQLite", "MetroDatabase\nprofile\nfavorite_routes", "#fef2f2", "#ef4444")
    box(800, 745, 1220, 925, "JSON ресурсы", "metro.ru.json\nmetro_schematic_points.json\nрезервный MetroSeed", "#f5f3ff", "#8b5cf6")
    box(1370, 745, 1730, 925, "OSLog / Design", "Диагностика\nСтили интерфейса\nAccessibility IDs", "#f8fafc", "#64748b")

    arrow((390, 190), (500, 190), (59, 130, 246))
    arrow((870, 190), (980, 190), (59, 130, 246))
    arrow((1280, 190), (1390, 190), (245, 158, 11))

    arrow((650, 270), (250, 410), (59, 130, 246))
    arrow((685, 270), (710, 410), (59, 130, 246))
    arrow((720, 270), (1170, 410), (59, 130, 246))
    arrow((755, 270), (1585, 410), (59, 130, 246))
    arrow((605, 270), (460, 745), (239, 68, 68))

    arrow((430, 510), (520, 510), (16, 185, 129))
    arrow((430, 555), (1440, 555), (16, 185, 129))
    arrow((1350, 510), (1440, 510), (16, 185, 129))
    arrow((1010, 745), (1585, 610), (139, 92, 246))
    arrow((1585, 610), (1010, 745), (139, 92, 246))

    legend_y = 1030
    legend = [
        ("UI слой", "#fff4e6", "#f59e0b"),
        ("Состояние приложения", "#e9f2ff", "#3b82f6"),
        ("Бизнес-логика", "#ecfdf3", "#10b981"),
        ("Данные", "#f5f3ff", "#8b5cf6"),
        ("Локальное хранение", "#fef2f2", "#ef4444"),
    ]
    x = 120
    for text, fill, outline in legend:
        draw.rounded_rectangle((x, legend_y, x + 34, legend_y + 34), radius=8, fill=fill, outline=outline, width=3)
        draw.text((x + 46, legend_y + 5), text, fill="black", font=small_font)
        x += 290

    img.save(path)


def set_run_font(run, *, name="Times New Roman", size=14, bold=False, italic=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_figure(doc: Document, image_path: Path, caption: str, width_inches: float):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = 0
    run = p.add_run()
    run.add_picture(str(image_path), width=Inches(width_inches))
    cap = doc.add_paragraph(caption, style="CaptionCustom")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_cover_page(doc: Document):
    add_center_line(doc, "Министерство науки и высшего образования Российской Федерации", size=12)
    add_center_line(doc, "Мытищинский филиал федерального государственного бюджетного образовательного учреждения высшего образования", size=11)
    add_center_line(doc, "«Московский государственный технический университет имени Н.Э. Баумана", size=11)
    add_center_line(doc, "(национальный исследовательский университет)»", size=11)
    add_center_line(doc, "(МФ МГТУ им. Н.Э. Баумана)", size=11, space_after=18)
    add_center_line(doc, "ФАКУЛЬТЕТ «Космический»", bold=True, size=12)
    add_center_line(doc, "КАФЕДРА «Прикладная математика, информатика и вычислительная техника»", bold=True, size=12, space_after=30)
    add_center_line(doc, "РАСЧЕТНО-ПОЯСНИТЕЛЬНАЯ ЗАПИСКА", bold=True, size=16)
    add_center_line(doc, "К ВЫПУСКНОЙ КВАЛИФИКАЦИОННОЙ РАБОТЕ", bold=True, size=14, space_after=18)
    add_center_line(doc, "НА ТЕМУ:", bold=True, size=14)
    add_center_line(doc, "Разработка мобильного приложения для построения", bold=True, size=15)
    add_center_line(doc, "доступных маршрутов в Московском метрополитене", bold=True, size=15, space_after=26)

    info = doc.add_table(rows=3, cols=3)
    info.alignment = WD_TABLE_ALIGNMENT.CENTER
    info.autofit = False
    widths = [Cm(4), Cm(7), Cm(4)]
    for row in info.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = widths[idx]

    set_cell_text(info.cell(0, 0), "Студент", bold=False)
    set_cell_text(info.cell(0, 1), "К3-64Б    ____________________", align=WD_ALIGN_PARAGRAPH.CENTER)
    set_cell_text(info.cell(0, 2), "А.С. Дайнес", align=WD_ALIGN_PARAGRAPH.RIGHT)
    set_cell_text(info.cell(1, 0), "Руководитель ВКР", bold=False)
    set_cell_text(info.cell(1, 1), "____________________", align=WD_ALIGN_PARAGRAPH.CENTER)
    set_cell_text(info.cell(1, 2), "____________________", align=WD_ALIGN_PARAGRAPH.RIGHT)
    set_cell_text(info.cell(2, 0), "Нормоконтролер", bold=False)
    set_cell_text(info.cell(2, 1), "____________________", align=WD_ALIGN_PARAGRAPH.CENTER)
    set_cell_text(info.cell(2, 2), "____________________", align=WD_ALIGN_PARAGRAPH.RIGHT)

    for row in info.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.first_line_indent = 0

    doc.add_paragraph("")
    add_center_line(doc, "2026 г.", size=14)
    doc.add_page_break()


def add_annotation(doc: Document):
    doc.add_paragraph("АННОТАЦИЯ", style="Heading 1")
    add_body_paragraph(
        doc,
        "Расчетно-пояснительная записка посвящена разработке мобильного приложения Accessibility Metro для построения маршрутов в Московском метрополитене с учетом параметров доступности. "
        "В документе рассмотрены актуальность темы, анализ существующих решений, архитектура приложения, используемые структуры данных, алгоритм маршрутизации, организация локального хранения, а также результаты тестирования."
    )
    add_body_paragraph(
        doc,
        "Ключевые слова: iOS, SwiftUI, SQLite, маршрутизация, доступность, Московский метрополитен, мобильное приложение, Dijkstra, accessibility, локальное хранение."
    )
    add_body_paragraph(
        doc,
        "Целью работы является разработка мобильного приложения, позволяющего подбирать маршрут по Московскому метро не только по кратчайшему расстоянию, но и по критерию удобства перемещения для различных категорий пользователей."
    )
    add_body_paragraph(doc, "В ходе выполнения работы были решены следующие задачи:")
    add_numbered_paragraphs(
        doc,
        [
            "Проведен анализ предметной области и существующих навигационных решений для метрополитена.",
            "Спроектирована архитектура мобильного приложения на платформе iOS с использованием SwiftUI.",
            "Реализована модель хранения данных о линиях, станциях, переходах и пользовательском профиле доступности.",
            "Разработан алгоритм построения маршрута, учитывающий параметры доступности станций и пересадок.",
            "Реализованы основные экраны: карта, поиск, профиль, избранные маршруты и карточка станции.",
            "Проведено функциональное тестирование и анализ полученного результата.",
        ],
    )
    add_body_paragraph(
        doc,
        "Практическая значимость работы заключается в создании прототипа приложения, которое может быть использовано как основа для дальнейшего развития сервисов доступной городской навигации."
    )
    doc.add_page_break()


def add_toc_page(doc: Document):
    doc.add_paragraph("СОДЕРЖАНИЕ", style="Heading 1")
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = 0
    add_toc(p)
    doc.add_page_break()


def add_intro(doc: Document):
    doc.add_paragraph("ВВЕДЕНИЕ", style="Heading 1")
    paras = [
        "Цифровые сервисы городской навигации в последние годы стали привычным инструментом для пользователей общественного транспорта. Наиболее востребованными функциями таких сервисов являются поиск станций, построение маршрута и оценка времени в пути. Однако в большинстве приложений основной критерий выбора маршрута сводится к кратчайшему или наиболее быстрому пути, тогда как индивидуальные особенности пассажиров учитываются слабо или не учитываются вовсе.",
        "Для части пользователей подобный подход оказывается недостаточным. Люди с ограниченной мобильностью, пользователи на кресле-коляске, слабовидящие пассажиры, а также пользователи, которым сложно преодолевать длинные переходы и лестничные марши, нуждаются не столько в формально кратчайшем, сколько в доступном и предсказуемом маршруте. В условиях крупной и сложной транспортной системы, какой является Московский метрополитен, задача учета доступности становится особенно актуальной.",
        "Объектом исследования в работе являются процессы построения маршрутов в системе метрополитена с учетом характеристик станций и переходов. Предметом исследования выступают методы представления транспортной сети в виде графовой модели, а также способы оценки удобства маршрута для различных категорий пользователей.",
        "Целью выпускной квалификационной работы является разработка мобильного приложения для платформы iOS, предназначенного для построения доступных маршрутов в Московском метрополитене с учетом пользовательского профиля и параметров станций.",
        "Для достижения поставленной цели необходимо решить следующие задачи: проанализировать предметную область и существующие решения; спроектировать архитектуру приложения; реализовать модель хранения справочных и пользовательских данных; разработать алгоритм построения маршрута с учетом доступности; спроектировать пользовательский интерфейс и основные экраны; провести тестирование разработанного прототипа.",
        "Методы исследования включают анализ предметной области, методы проектирования программных систем, объектно-ориентированное программирование, методы представления транспортной сети в виде графа, алгоритмы поиска кратчайшего пути, а также подходы к проектированию доступных пользовательских интерфейсов.",
    ]
    for text in paras:
        add_body_paragraph(doc, text)


def add_chapter_1(doc: Document):
    doc.add_paragraph("1 Общетехническое обоснование", style="Heading 1")
    doc.add_paragraph("1.1 Актуальность темы исследования", style="Heading 2")
    for text in [
        "Большинство навигационных приложений для метрополитена ориентированы на минимизацию времени поездки или числа пересадок. Такой подход удобен для массового пользователя, однако он не отражает реальных потребностей пассажиров, для которых критичны наличие лифтов, отсутствие длинных лестниц, удобство пересадок и наличие тактильной навигации.",
        "С точки зрения инклюзивного дизайна и современных подходов к accessibility, навигационный сервис должен адаптироваться под пользователя, а не пользователь — под ограничения маршрутизатора. Следовательно, задача построения маршрутов по критерию доступности имеет не только практическую, но и социальную значимость.",
        "Актуальность темы также обусловлена развитием мобильных iOS-приложений, поддержкой системных средств доступности Apple и наличием спроса на персонализированные транспортные сервисы. Создание приложения, учитывающего параметры доступности, может повысить комфорт использования метрополитена и расширить круг людей, способных уверенно пользоваться городской инфраструктурой.",
    ]:
        add_body_paragraph(doc, text)

    doc.add_paragraph("1.2 Цель и задачи выпускной квалификационной работы", style="Heading 2")
    add_body_paragraph(
        doc,
        "Целью выпускной квалификационной работы является разработка мобильного iOS-приложения Accessibility Metro, обеспечивающего построение маршрутов в Московском метрополитене с учетом параметров доступности станций и пересадок."
    )
    add_body_paragraph(doc, "Для достижения цели были сформулированы следующие задачи:")
    add_numbered_paragraphs(
        doc,
        [
            "Исследовать специфику навигации в метрополитене с точки зрения доступности маршрута.",
            "Выделить набор характеристик станции, влияющих на удобство перемещения.",
            "Спроектировать структуру данных для линий, станций, переходов и пользовательского профиля.",
            "Реализовать алгоритм поиска маршрута по минимальной сложности.",
            "Разработать пользовательский интерфейс с картой, поиском и экраном станции.",
            "Организовать локальное хранение пользовательского профиля и избранных маршрутов.",
            "Провести тестирование основных пользовательских сценариев.",
        ],
    )

    doc.add_paragraph("1.3 Обзор существующих решений", style="Heading 2")
    for text in [
        "В качестве ближайших аналогов можно рассматривать приложения «Яндекс Метро», «Метро Москвы», а также картографические сервисы общего назначения, например 2ГИС и Google Maps. Все перечисленные решения позволяют строить маршрут в транспортной сети и получать базовую информацию о пересадках.",
        "Сильной стороной существующих сервисов является удобство интерфейса, высокая скорость работы и актуальность справочных данных. Однако в большинстве случаев критерий доступности либо не выделяется как самостоятельный параметр, либо представлен фрагментарно. Пользователь получает кратчайший маршрут, но не всегда может заранее оценить наличие лифта, число лестничных участков, удобство пересадки и пригодность станции для конкретного профиля мобильности.",
        "Таким образом, ниша персонализированной метро-навигации с учетом специальных потребностей пользователя остается недостаточно закрытой. Accessibility Metro решает эту задачу за счет собственной модели станции, профиля пользователя и маршрутизации по критерию сложности прохождения пути.",
    ]:
        add_body_paragraph(doc, text)

    table = doc.add_table(rows=1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    headers = ["Решение", "Основной сценарий", "Учет доступности", "Ограничения"]
    for idx, text in enumerate(headers):
        set_cell_text(table.cell(0, idx), text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    data = [
        ("Яндекс Метро", "Построение маршрута и время в пути", "Ограниченный", "Маршрут ориентирован в первую очередь на скорость"),
        ("2ГИС / Google Maps", "Общая транспортная навигация", "Частичный", "Нет детализированной модели станции метро"),
        ("Метро Москвы", "Справочная информация и поездка", "Фрагментарный", "Не все параметры доступны как критерий маршрутизации"),
        ("Accessibility Metro", "Доступный маршрут по профилю пользователя", "Базовый встроенный", "Прототип, ориентированный на локальные данные"),
    ]
    for row in data:
        cells = table.add_row().cells
        for idx, text in enumerate(row):
            set_cell_text(cells[idx], text, align=WD_ALIGN_PARAGRAPH.LEFT if idx != 2 else WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph("Таблица 1 — Сравнение рассматриваемых решений", style="CaptionCustom")

    doc.add_paragraph("1.4 Постановка задачи", style="Heading 2")
    for text in [
        "Требуется разработать мобильное приложение, которое на основе модели Московского метрополитена и профиля пользователя строит маршрут по критерию минимальной сложности перемещения. Система должна позволять выбирать начальную и конечную станции, сохранять профиль доступности, просматривать подробную информацию о станции и повторно открывать избранные маршруты.",
        "В отличие от классической навигации, где стоимость ребра графа, как правило, зависит от времени или расстояния, в рамках данной работы вводится дополнительная функция оценки stationCost, учитывающая признаки станции: наличие лифта, эскалатора, лестниц, тактильной навигации, широкого турникета, помощи персонала, сложность пересадки и величину зазора платформы.",
    ]:
        add_body_paragraph(doc, text)


def add_chapter_2(doc: Document):
    doc.add_paragraph("2 Решение задачи", style="Heading 1")
    doc.add_paragraph("2.1 Архитектура приложения", style="Heading 2")
    for text in [
        "Приложение построено как локальный iOS-клиент на базе SwiftUI. Архитектурно оно состоит из уровня представления, уровня состояния приложения, уровня бизнес-логики и уровня данных. Точка входа SwiftMetroApp создает общий объект состояния MetroAppStore и передает его в дерево SwiftUI-представлений через environmentObject.",
        "MetroAppStore выполняет роль единого контейнера состояния. Он хранит выбранные станции, найденный маршрут, профиль пользователя, список избранных маршрутов и активную вкладку интерфейса. Через него же осуществляется взаимодействие с репозиторием данных, локальной базой SQLite и алгоритмом маршрутизации.",
        "Бизнес-логика разделена на специализированные модули: RouteEngine отвечает за построение маршрута, AccessibilityInstructionEngine — за расчет стоимости станции и генерацию рекомендаций по профилю, MetroMapRenderModel — за подготовку данных для визуализации схемы метро.",
    ]:
        add_body_paragraph(doc, text)
    add_figure(doc, ARCH_IMG, "Рисунок 1 — Архитектура приложения Accessibility Metro", 6.6)

    doc.add_paragraph("2.2 Организация справочных данных", style="Heading 2")
    for text in [
        "Справочные данные о линиях, станциях и переходах поступают из JSON-ресурса metro.ru.json. В случае недоступности основного ресурса приложение использует резервный набор MetroSeed, встроенный в проект. Такой подход повышает устойчивость прототипа и делает его пригодным для автономной демонстрации.",
        "После загрузки данных они преобразуются в объекты MetroLine, MetroStation и MetroConnection. Затем MetroRepository формирует словари linesById и stationsById, а также таблицу смежности adjacency. Отдельно формируется набор coreStations, который исключает линии МЦК и МЦД, если они присутствуют в источнике данных.",
        "Для ускорения поиска по названию станции репозиторий создает нормализованные поисковые индексы и наборы префиксов. Благодаря этому приложение может быстро предлагать станции даже при частичном вводе названия.",
    ]:
        add_body_paragraph(doc, text)

    doc.add_paragraph("2.3 Модель станции и параметров доступности", style="Heading 2")
    for text in [
        "Ключевым отличием приложения является расширенная модель станции. Помимо идентификатора, названия, координат и принадлежности к линии, каждая станция содержит поле accessibility типа StationAccessibility. В нем хранятся признаки, влияющие на удобство прохождения станции: наличие лифта, эскалатора, лестниц, тактильной навигации, широкого турникета, помощи персонала, а также числовые параметры stairsScore, transferComplexity и platformGap.",
        "Доступность станции вычисляется на этапе подготовки справочных данных. Для каждой станции вызывается функция makeAccessibility, которая на основе идентификатора, порядкового номера станции на линии и признака пересадочности формирует структуру StationAccessibility. Таким образом, экран станции не выполняет вычисление заново, а использует уже подготовленные данные модели.",
    ]:
        add_body_paragraph(doc, text)

    t = doc.add_table(rows=1, cols=3)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, text in enumerate(["Поле", "Назначение", "Влияние на маршрут"]):
        set_cell_text(t.cell(0, idx), text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    rows = [
        ("hasElevator", "Наличие лифта", "Снижает стоимость для профилей, которым важен безбарьерный проход"),
        ("hasEscalator", "Наличие эскалатора", "Снижает сложность подъема для маломобильных пользователей"),
        ("hasStairs", "Наличие лестниц", "Увеличивает стоимость при ограниченной мобильности"),
        ("hasTactileNavigation", "Тактильная навигация", "Повышает удобство для слабовидящих пользователей"),
        ("hasWideGate", "Широкий турникет", "Влияет на маршрут пользователя на коляске"),
        ("hasStaffHelp", "Помощь персонала", "Снижает риск сложной пересадки"),
    ]
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            set_cell_text(cells[i], val)
    doc.add_paragraph("Таблица 2 — Основные параметры доступности станции", style="CaptionCustom")

    doc.add_paragraph("2.4 Алгоритм построения маршрута", style="Heading 2")
    for text in [
        "Алгоритм маршрутизации реализован в классе RouteEngine. С точки зрения теории графов линии и станции метро представляются ориентированным взвешенным графом, где вершинами являются станции, а ребрами — переезды между соседними станциями и переходы между пересадочными узлами.",
        "В основе поиска лежит модифицированный алгоритм Дейкстры. Каждой вершине сопоставляется накопленная стоимость distance. При обходе соседей вычисляется candidate = distance[current] + edgeCost(edge, target, profile), после чего происходит релаксация ребра, если найденный путь оказался выгоднее.",
        "Функция edgeCost устроена неоднородно. Для обычного движения по линии берется базовая стоимость baseCost и добавляется часть stationCost. Для пересадки полный stationCost учитывается целиком. Это отражает идею, что неудобство станции особенно важно именно в точке пересадки, где пользователь сталкивается с лестницами, лифтами, длинными переходами и вспомогательной инфраструктурой.",
        "После восстановления пути RouteEngine формирует не только список stationIds, но и человекочитаемые шаги маршрута: старт, поездка по линии, пересадка и прибытие. Для каждого участка вычисляется направление движения и число станций между началом и концом сегмента, что повышает понятность результата для пользователя.",
    ]:
        add_body_paragraph(doc, text)

    doc.add_paragraph("2.5 Реализация пользовательского интерфейса", style="Heading 2")
    for text in [
        "Интерфейс разработан с использованием SwiftUI и состоит из трех основных вкладок: «Карта», «Избранное» и «Профиль». Экран карты является центральным сценарием работы приложения. Он объединяет схему метро, выбор начальной и конечной станции, поисковую панель и отображение рассчитанного маршрута.",
        "Первый запуск сопровождается onboarding-экраном, где пользователь выбирает свой профиль доступности: слабовидящий пользователь, пользователь на коляске, пользователь с ограниченной мобильностью или пользователь без ограничений. Выбранный профиль влияет как на маршрут, так и на текстовые рекомендации на экране станции.",
        "Для каждой станции доступен отдельный экран с подробной информацией: название, линия, перечень параметров доступности, инструкции для выбранного профиля, а также список соседних станций и пересадок. Такой подход позволяет использовать приложение не только как маршрутизатор, но и как справочник по инфраструктуре станций.",
    ]:
        add_body_paragraph(doc, text)

    doc.add_paragraph("2.6 Организация локального хранения", style="Heading 2")
    for text in [
        "Пользовательские данные приложения сохраняются локально в SQLite через собственную обертку MetroDatabase. В отличие от справочной информации о метро, которая загружается из JSON и хранится в памяти, локальная база содержит только изменяемые пользовательские данные.",
        "В базе созданы две таблицы. Таблица profile содержит тип профиля доступности, сериализованные веса accessibility-параметров и признак прохождения onboarding. Таблица favorite_routes хранит избранные маршруты в виде идентификаторов начальной и конечной станции, названия маршрута и времени создания записи.",
        "Выбор SQLite обусловлен простотой встраивания, отсутствием отдельного серверного процесса и достаточной функциональностью для задач прототипа. Хранилище размещается в Application Support, что соответствует типичному жизненному циклу пользовательских данных iOS-приложения.",
    ]:
        add_body_paragraph(doc, text)

    db_table = doc.add_table(rows=1, cols=3)
    db_table.style = "Table Grid"
    for idx, text in enumerate(["Таблица", "Ключевые поля", "Назначение"]):
        set_cell_text(db_table.cell(0, idx), text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    db_rows = [
        ("profile", "accessibility_class, weights_json, completed_onboarding", "Хранение профиля пользователя и настроек доступности"),
        ("favorite_routes", "from_station_id, to_station_id, title, created_at", "Хранение избранных маршрутов"),
    ]
    for row in db_rows:
        cells = db_table.add_row().cells
        for idx, text in enumerate(row):
            set_cell_text(cells[idx], text)
    doc.add_paragraph("Таблица 3 — Структура локального хранилища", style="CaptionCustom")

    doc.add_paragraph("2.7 Тестирование приложения", style="Heading 2")
    for text in [
        "В рамках работы было проведено функциональное тестирование основных пользовательских сценариев: первичная настройка профиля, выбор начальной и конечной станции, перестановка маршрута, построение пути, сохранение маршрута в избранное и повторное открытие сохраненного маршрута.",
        "Отдельно была проверена работа алгоритма маршрутизации для различных профилей доступности. Результаты показали, что при изменении профиля путь действительно может отличаться: для пользователя без ограничений выбирается маршрут, близкий к кратчайшему по графу, тогда как для пользователя на коляске или слабовидящего пассажира предпочтение отдается более доступному пути с меньшей совокупной сложностью.",
        "Также были протестированы сценарии отказоустойчивости: отсутствие сохраненного профиля, пустое избранное, попытка построить маршрут от станции до самой себя и обработка ошибки чтения локального хранилища. Во всех указанных случаях приложение переходит в корректное состояние и не завершает работу аварийно.",
    ]:
        add_body_paragraph(doc, text)

    doc.add_paragraph("2.8 Перспективы развития", style="Heading 2")
    for text in [
        "Перспективами развития проекта являются подключение актуального внешнего источника данных о доступности станций, расширение модели метро до полного покрытия МЦК и МЦД, а также реализация более сложной персонализации профиля пользователя.",
        "Дополнительно может быть реализована интеграция с геопозицией, голосовые подсказки для слабовидящих пользователей, экспорт избранных маршрутов, а также сбор статистики по построенным маршрутам для дальнейшего обучения модели оценки доступности.",
    ]:
        add_body_paragraph(doc, text)


def add_conclusion(doc: Document):
    doc.add_paragraph("ЗАКЛЮЧЕНИЕ", style="Heading 1")
    for text in [
        "В ходе выполнения выпускной квалификационной работы было разработано мобильное iOS-приложение Accessibility Metro, предназначенное для построения маршрутов в Московском метрополитене с учетом параметров доступности. В отличие от традиционного подхода, ориентированного исключительно на кратчайший путь, предложенное решение учитывает особенности пользователя и инфраструктуры станции.",
        "В рамках работы были решены задачи анализа предметной области, проектирования архитектуры, разработки модели станции и пользовательского профиля, реализации алгоритма маршрутизации, проектирования пользовательского интерфейса и организации локального хранения данных. Проведенное тестирование подтвердило работоспособность основных сценариев и корректность различий в маршрутах для разных профилей доступности.",
        "Полученный результат можно рассматривать как рабочий прототип персонализированной транспортной навигации. Практическая значимость разработки заключается в возможности использовать заложенные подходы как основу для дальнейшего создания полнофункционального городского сервиса доступного передвижения.",
    ]:
        add_body_paragraph(doc, text)


def add_sources(doc: Document):
    doc.add_paragraph("СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", style="Heading 1")
    sources = [
        "SwiftUI. Apple Developer Documentation. URL: https://developer.apple.com/documentation/swiftui (дата обращения: 05.06.2026).",
        "SwiftUI apps. Apple Developer Documentation. URL: https://developer.apple.com/documentation/technologyoverviews/swiftui (дата обращения: 05.06.2026).",
        "Accessibility. Apple Human Interface Guidelines. URL: https://developer.apple.com/design/human-interface-guidelines/accessibility (дата обращения: 05.06.2026).",
        "Drawing and graphics. Apple Developer Documentation. URL: https://developer.apple.com/documentation/swiftui/drawing-and-graphics (дата обращения: 05.06.2026).",
        "Xcode. Apple Developer Documentation. URL: https://developer.apple.com/documentation/xcode/ (дата обращения: 05.06.2026).",
        "OSLog. Apple Developer Documentation. URL: https://developer.apple.com/documentation/os/oslog (дата обращения: 05.06.2026).",
        "SQLite Documentation. URL: https://www.sqlite.org/docs.html (дата обращения: 05.06.2026).",
        "Dijkstra’s algorithm. URL: https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm (дата обращения: 05.06.2026).",
        "WCAG 2 Overview. W3C Web Accessibility Initiative. URL: https://www.w3.org/WAI/standards-guidelines/wcag/ (дата обращения: 05.06.2026).",
        "Исходный код проекта Accessibility Metro: SwiftMetroApp.swift, MetroAppStore.swift, RouteEngine.swift, MetroRepository.swift, MetroDatabase.swift, AccessibilityInstructionEngine.swift, MetroMapRenderModel.swift.",
    ]
    add_numbered_paragraphs(doc, sources)


def add_appendix(doc: Document):
    doc.add_paragraph("ПРИЛОЖЕНИЕ А", style="Heading 1")
    add_body_paragraph(
        doc,
        "В приложении А приведены ключевые элементы архитектуры приложения. В качестве основных модулей выделены уровень представления, контейнер состояния, алгоритм построения маршрута, репозиторий справочных данных и локальное хранилище."
    )
    add_figure(doc, ARCH_IMG, "Рисунок А.1 — Сводная архитектурная схема приложения", 6.5)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    build_architecture_image(ARCH_IMG)

    doc = Document()
    configure_document(doc)
    add_cover_page(doc)
    add_annotation(doc)
    add_toc_page(doc)
    add_intro(doc)
    add_chapter_1(doc)
    add_chapter_2(doc)
    add_conclusion(doc)
    add_sources(doc)
    add_appendix(doc)
    doc.save(OUTPUT_DOCX)
    print(OUTPUT_DOCX)


if __name__ == "__main__":
    main()
