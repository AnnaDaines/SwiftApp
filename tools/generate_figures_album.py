from __future__ import annotations

import importlib.util
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image, ImageFont


ROOT = Path("/Users/annadaines/Desktop/IOS/AccesabilityMetro")
ARTIFACTS = ROOT / "artifacts"
TOOLS = ROOT / "tools"
SOURCE_SCRIPT = TOOLS / "generate_chapter2_full_report.py"
OUTPUT_ASSETS = ARTIFACTS / "figures_large_text"
OUTPUT_DOCX = ARTIFACTS / "Рисунки к разделу 2 Accessibility Metro.docx"

FONT_SCALE = 1.34


def load_chapter2_module():
    spec = importlib.util.spec_from_file_location("chapter2_figures", SOURCE_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Не удалось загрузить {SOURCE_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def scaled_font_factory(size=26, bold=False):
    scaled_size = max(10, round(size * FONT_SCALE))
    candidates = [
        (
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
            if bold
            else "/System/Library/Fonts/Supplemental/Arial.ttf"
        ),
        (
            "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"
            if bold
            else "/System/Library/Fonts/Supplemental/Times New Roman.ttf"
        ),
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, scaled_size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_load_pipeline(module, path):
    image, draw = module.new_canvas("Конвейер подготовки локального набора метро")
    items = [
        ("metro.ru.json", "21 линия\n452 записи станций", "#F3EDFA", "#7A55A3"),
        ("JSONDecoder", "HHCity · HHLine\nHHStation", "#EAF3FA", "#2E75B6"),
        ("Нормализация", "координаты,\nпорядок станций,\nназвания", "#FFF3E3", "#E3932E"),
        ("Построение графа", "соседние станции,\nкольца,\nпересадки", "#EAF6EF", "#3A9861"),
        ("Репозиторий", "словари,\nadjacency,\nпоисковые индексы", "#EEF6F7", "#3E8790"),
    ]
    x = 70
    for index, item in enumerate(items):
        module.box(draw, (x, 310, x + 285, 660), *item, title_size=25, body_size=20)
        if index < len(items) - 1:
            module.arrow(draw, (x + 285, 485), (x + 355, 485))
        x += 355
    module.box(
        draw,
        (590, 785, 1210, 955),
        "Резервный сценарий",
        "при ошибке чтения применяется MetroSeed.moscow",
        "#FCECEC",
        "#B45B5B",
        26,
        21,
    )
    module.arrow(draw, (900, 785), (900, 680), "#B45B5B")
    image.save(path)


def make_module_sequence(module, path):
    image, draw = module.new_canvas("Последовательность взаимодействия модулей при построении маршрута")
    xs = [170, 510, 850, 1190, 1530]
    titles = ["Пользователь", "SwiftUI", "MetroApp\nStore", "RouteEngine", "Repository /\nSQLite"]
    for x, title in zip(xs, titles):
        module.box(draw, (x - 125, 125, x + 125, 225), title, "", "#F7FAFC", "#55738B", 23, 18)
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
        module.arrow(draw, (xs[start], y), (xs[end], y), "#2E75B6", 4)
        module.multiline_center(
            draw,
            (min(xs[start], xs[end]) + 15, y - 48, max(xs[start], xs[end]) - 15, y - 5),
            label,
            module.font(18),
        )
    image.save(path)


def make_user_data_pipeline(module, path):
    image, draw = module.new_canvas("Логика обработки пользовательских данных")
    items = [
        ("Действие", "выбор профиля,\nстанций или\nмаршрута", "#FFF3E3", "#E3932E"),
        ("Валидация", "проверка\nстанции,\nрежима выбора и\nсостояния", "#EAF3FA", "#2E75B6"),
        ("Изменение\nstate", "@Published-\nсвойства\nMetroAppStore", "#EAF6EF", "#3A9861"),
        ("Вычисление", "поиск,\nмаршрут,\nинструкции\nдоступности", "#F3EDFA", "#7A55A3"),
        ("Сохранение", "профиль и\nизбранные\nмаршруты", "#FCECEC", "#B45B5B"),
        ("Обновление\nUI", "реактивная\nперерисовка\nSwiftUI", "#EEF6F7", "#3E8790"),
    ]
    x = 70
    for index, (title, subtitle, fill, outline) in enumerate(items):
        module.box(draw, (x, 330, x + 245, 650), title, subtitle, fill, outline, 25, 19)
        if index < len(items) - 1:
            module.arrow(draw, (x + 245, 490), (x + 285, 490), "#526777")
        x += 285
    draw.rounded_rectangle((435, 760, 1365, 925), radius=25, fill="#F7FAFC", outline="#65717C", width=4)
    module.multiline_center(
        draw,
        (465, 775, 1335, 910),
        "Ошибки локального хранилища не блокируют интерфейс:\n"
        "сообщение сохраняется в storageError и отображается в профиле",
        module.font(23),
    )
    module.arrow(draw, (900, 760), (900, 665), "#65717C")
    image.save(path)


def make_search_pipeline(module, path):
    image, draw = module.new_canvas("Организация поиска станции")
    items = [
        ("Исходная строка", "«Парк Культуры»", "#FFF3E3", "#E3932E"),
        ("Нормализация", "trim · case folding\nlowercased", "#EAF3FA", "#2E75B6"),
        ("Префиксы", "«п» · «па» · «пар»\nи префиксы слов", "#EAF6EF", "#3A9861"),
        ("Кэш результатов", "prefixResults\n5 251 ключ", "#F3EDFA", "#7A55A3"),
        ("Результат поиска", "станция · линия\nцвет линии", "#EEF6F7", "#3E8790"),
    ]
    x = 70
    for index, item in enumerate(items):
        module.box(draw, (x, 310, x + 285, 680), *item, title_size=25, body_size=20)
        if index < len(items) - 1:
            module.arrow(draw, (x + 285, 495), (x + 355, 495))
        x += 355
    image.save(path)


def make_graph_model(module, path):
    image, draw = module.new_canvas("Представление метрополитена в виде взвешенного графа")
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

    # Labels are deliberately offset from the markers so they never overlap the graph edges.
    label_offsets = {
        "A": (0, -78),
        "B": (0, 76),
        "C": (0, -78),
        "D": (-74, 0),
        "E": (0, 76),
        "F": (0, -78),
    }
    for name, (x, y, color) in nodes.items():
        draw.ellipse((x - 30, y - 30, x + 30, y + 30), fill="white", outline=color, width=10)
        dx, dy = label_offsets[name]
        module.multiline_center(draw, (x + dx - 42, y + dy - 24, x + dx + 42, y + dy + 24), name, module.font(24, True))

    module.multiline_center(
        draw,
        (360, 250, 780, 330),
        "обычные рёбра:\nbaseCost = 1,0",
        module.font(24),
    )
    module.multiline_center(
        draw,
        (945, 465, 1330, 600),
        "ребро пересадки:\nbaseCost = 0,2\n+ полная\naccessibility-стоимость",
        module.font(23),
    )
    module.multiline_center(
        draw,
        (250, 850, 1550, 970),
        "Вершина графа соответствует станции конкретной линии; пересадочный узел\n"
        "образуется специальными двунаправленными связями.",
        module.font(24),
    )
    image.save(path)


def make_dijkstra(module, path):
    image, draw = module.new_canvas("Алгоритм поиска маршрута минимальной сложности")
    steps = [
        ((650, 125, 1150, 235), "Проверка исходных станций", "#EAF3FA", "#2E75B6"),
        ((650, 285, 1150, 395), "Инициализация distance,\nprevious и queue", "#F3EDFA", "#7A55A3"),
        ((650, 445, 1150, 555), "Выбор вершины с минимальным\ndistance", "#EAF6EF", "#3A9861"),
        ((650, 605, 1150, 715), "Релаксация соседних рёбер", "#FFF3E3", "#E3932E"),
        ((650, 765, 1150, 875), "Восстановление пути и\nформирование шагов", "#EEF6F7", "#3E8790"),
    ]

    for index, (xy, title, fill, outline) in enumerate(steps):
        module.box(draw, xy, title, "", fill, outline, 24, 19)
        if index < len(steps) - 1:
            module.arrow(draw, (900, xy[3]), (900, steps[index + 1][0][1]), "#526777", 5)

    module.box(
        draw,
        (1250, 430, 1680, 690),
        "Критерий завершения",
        "достигнута конечная станция\nили очередь исчерпана",
        "#FCECEC",
        "#B45B5B",
        25,
        20,
    )
    module.arrow(draw, (1150, 500), (1250, 500), "#B45B5B", 5)

    # Iteration arrow: starts after edge relaxation and returns to vertex selection.
    # It is routed around the blocks with a clean arrowhead at the left edge of the selection block.
    loop_color = "#526777"
    loop_points = [
        (650, 820),
        (430, 815),
        (365, 705),
        (430, 590),
        (650, 500),
    ]
    draw.line(loop_points, fill=loop_color, width=5, joint="curve")
    # Arrowhead aligned with the final segment into the selection block.
    module.arrow(draw, (585, 525), (650, 500), loop_color, 5)

    image.save(path)


def generate_large_text_diagrams():
    module = load_chapter2_module()
    module.font = scaled_font_factory
    OUTPUT_ASSETS.mkdir(parents=True, exist_ok=True)

    makers = [
        ("architecture.png", module.make_architecture),
        ("module_sequence.png", lambda path: make_module_sequence(module, path)),
        ("user_data_pipeline.png", lambda path: make_user_data_pipeline(module, path)),
        ("data_model.png", module.make_data_model),
        ("graph_model.png", lambda path: make_graph_model(module, path)),
        ("load_pipeline.png", lambda path: make_load_pipeline(module, path)),
        ("search_pipeline.png", lambda path: make_search_pipeline(module, path)),
        ("dijkstra.png", lambda path: make_dijkstra(module, path)),
        ("accessibility_formula.png", module.make_accessibility_formula),
        ("ui_navigation.png", module.make_ui_navigation),
        ("sqlite_schema.png", module.make_sqlite_schema),
        ("test_strategy.png", module.make_test_strategy),
    ]
    for filename, maker in makers:
        maker(OUTPUT_ASSETS / filename)


def set_cell_free_page(section, landscape: bool):
    if landscape:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width = Cm(29.7)
        section.page_height = Cm(21.0)
        margin = Cm(1.15)
    else:
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        margin = Cm(1.35)

    section.top_margin = margin
    section.bottom_margin = margin
    section.left_margin = margin
    section.right_margin = margin
    section.header_distance = Cm(0.4)
    section.footer_distance = Cm(0.5)


def set_repeatable_font(run, size: float, bold=False):
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold


def image_size_cm(image_path: Path, max_width_cm: float, max_height_cm: float):
    with Image.open(image_path) as image:
        width_px, height_px = image.size
    ratio = width_px / height_px
    width_cm = max_width_cm
    height_cm = width_cm / ratio
    if height_cm > max_height_cm:
        height_cm = max_height_cm
        width_cm = height_cm * ratio
    return width_cm, height_cm


def add_figure_page(doc: Document, section, image_path: Path, caption: str, landscape: bool):
    max_width = 27.0 if landscape else 17.8
    max_height = 16.1 if landscape else 24.7
    width_cm, _ = image_size_cm(image_path, max_width, max_height)

    picture_paragraph = doc.add_paragraph()
    picture_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    picture_paragraph.paragraph_format.space_before = Pt(0)
    picture_paragraph.paragraph_format.space_after = Pt(7)
    picture_paragraph.paragraph_format.keep_with_next = True
    picture_paragraph.add_run().add_picture(str(image_path), width=Cm(width_cm))

    caption_paragraph = doc.add_paragraph()
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph.paragraph_format.space_before = Pt(0)
    caption_paragraph.paragraph_format.space_after = Pt(0)
    caption_paragraph.paragraph_format.keep_together = True
    run = caption_paragraph.add_run(caption)
    set_repeatable_font(run, 18)

def build_document():
    figures = [
        (OUTPUT_ASSETS / "architecture.png", "Рисунок 2.1 – Общая архитектура мобильного приложения Accessibility Metro", True),
        (OUTPUT_ASSETS / "module_sequence.png", "Рисунок 2.2 – Последовательность взаимодействия модулей при построении маршрута", True),
        (OUTPUT_ASSETS / "user_data_pipeline.png", "Рисунок 2.3 – Логика обработки пользовательских данных", True),
        (OUTPUT_ASSETS / "data_model.png", "Рисунок 2.4 – Структура основных моделей предметной области", True),
        (OUTPUT_ASSETS / "graph_model.png", "Рисунок 2.5 – Представление станций и пересадок в виде взвешенного графа", True),
        (OUTPUT_ASSETS / "load_pipeline.png", "Рисунок 2.6 – Конвейер загрузки и подготовки локальных данных", True),
        (OUTPUT_ASSETS / "search_pipeline.png", "Рисунок 2.7 – Формирование и использование префиксного поискового индекса", True),
        (OUTPUT_ASSETS / "dijkstra.png", "Рисунок 2.8 – Блок-схема построения маршрута методом Дейкстры", True),
        (OUTPUT_ASSETS / "accessibility_formula.png", "Рисунок 2.9 – Составляющие профильной стоимости станции", True),
        (OUTPUT_ASSETS / "ui_navigation.png", "Рисунок 2.10 – Навигационная структура пользовательского интерфейса приложения", True),
        (ARTIFACTS / "screenshots" / "01_onboarding.png", "Рисунок 2.11 – Интерфейс первичной настройки профиля доступности", False),
        (ARTIFACTS / "screenshots" / "02_map.png", "Рисунок 2.12 – Главное окно приложения с интерактивной картой метро", False),
        (ARTIFACTS / "screenshots" / "03_search.png", "Рисунок 2.13 – Интерфейс поиска станций по запросу «Парк»", False),
        (ARTIFACTS / "screenshots" / "04_route.png", "Рисунок 2.14 – Интерактивная карта с построенным маршрутом", False),
        (ARTIFACTS / "screenshots" / "05_station.png", "Рисунок 2.15 – Представление информации о станции «Комсомольская»", False),
        (ARTIFACTS / "screenshots" / "06_favorites.png", "Рисунок 2.16 – Интерфейс управления избранными маршрутами", False),
        (ARTIFACTS / "screenshots" / "07_profile.png", "Рисунок 2.17 – Интерфейс настройки профиля пользователя", False),
        (OUTPUT_ASSETS / "sqlite_schema.png", "Рисунок 2.18 – Структура локальной базы данных приложения", True),
        (OUTPUT_ASSETS / "test_strategy.png", "Рисунок 2.19 – Уровни проверки приложения Accessibility Metro", True),
    ]

    missing = [str(path) for path, _, _ in figures if not path.exists()]
    if missing:
        raise FileNotFoundError("Отсутствуют рисунки:\n" + "\n".join(missing))

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(14)

    first_landscape = figures[0][2]
    set_cell_free_page(doc.sections[0], first_landscape)

    for index, (image_path, caption, landscape) in enumerate(figures):
        if index == 0:
            section = doc.sections[0]
        else:
            section = doc.add_section(WD_SECTION.NEW_PAGE)
            set_cell_free_page(section, landscape)
        add_figure_page(doc, section, image_path, caption, landscape)

    doc.core_properties.title = "Рисунки к разделу 2 Accessibility Metro"
    doc.core_properties.subject = "Иллюстративный материал расчетно-пояснительной записки"
    doc.core_properties.author = "Accessibility Metro"
    doc.save(OUTPUT_DOCX)
    return OUTPUT_DOCX


if __name__ == "__main__":
    generate_large_text_diagrams()
    print(build_document())
