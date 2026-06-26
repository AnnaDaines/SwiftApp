from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path("/Users/annadaines/Desktop/IOS/AccesabilityMetro")
OUTPUT = ROOT / "artifacts" / "Приложение Б - Руководство оператора Accessibility Metro.docx"

PAGE_WIDTH_DXA = 11906
CONTENT_WIDTH_DXA = 9638
FONT = "Times New Roman"
INK = "000000"


def set_run_font(run, size=13.5, bold=None, italic=None):
    run.font.name = FONT
    rpr = run._element.get_or_add_rPr()
    rpr.rFonts.set(qn("w:ascii"), FONT)
    rpr.rFonts.set(qn("w:hAnsi"), FONT)
    rpr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(INK)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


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
    normal.font.name = FONT
    normal.font.size = Pt(13.5)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.first_line_indent = Cm(1.25)
    normal.paragraph_format.line_spacing = 1.4
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.widow_control = True

    for name, size in (("Heading 1", 16), ("Heading 2", 15), ("Heading 3", 14)):
        style = doc.styles[name]
        style.font.name = FONT
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(INK)
        style._element.rPr.rFonts.set(qn("w:ascii"), FONT)
        style._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
        style._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        style.paragraph_format.first_line_indent = Cm(0)
        style.paragraph_format.line_spacing = 1.5
        style.paragraph_format.space_before = Pt(6)
        style.paragraph_format.space_after = Pt(12)
        style.paragraph_format.keep_with_next = True

    bullet = doc.styles["List Bullet"]
    bullet.font.name = FONT
    bullet.font.size = Pt(13.5)
    bullet._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    bullet._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    bullet._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    bullet.paragraph_format.left_indent = Cm(1.25)
    bullet.paragraph_format.first_line_indent = Cm(-0.63)
    bullet.paragraph_format.line_spacing = 1.35
    bullet.paragraph_format.space_after = Pt(0)

    doc.core_properties.title = "Приложение Б. Руководство оператора Accessibility Metro"
    doc.core_properties.subject = "Руководство по эксплуатации мобильного приложения"
    doc.core_properties.author = "Accessibility Metro"
    doc.core_properties.keywords = "iOS, SwiftUI, метро, доступность, руководство оператора"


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
    set_run_font(run, size=12)


def start_numbered_section(doc):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)
    section.footer.is_linked_to_previous = False
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    add_page_field(p)
    pg_num_type = OxmlElement("w:pgNumType")
    pg_num_type.set(qn("w:start"), "1")
    section._sectPr.append(pg_num_type)


def spacer(doc, points):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(points)
    p.paragraph_format.first_line_indent = Cm(0)
    return p


def centered(doc, text, size=14, bold=False, italic=False, after=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(after)
    set_run_font(p.add_run(text), size=size, bold=bold, italic=italic)
    return p


def right(doc, text, size=14, after=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(after)
    set_run_font(p.add_run(text), size=size)
    return p


def body(doc, text, bold_lead=None, keep=False):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.keep_together = keep
    if bold_lead and text.startswith(bold_lead):
        rest = text[len(bold_lead):]
        set_run_font(p.add_run(bold_lead), bold=True)
        set_run_font(p.add_run(rest))
    else:
        set_run_font(p.add_run(text))
    return p


def bullet(doc, lead, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if lead:
        set_run_font(p.add_run(lead), bold=True)
    set_run_font(p.add_run(text))
    return p


def page_header(doc, title=None):
    centered(doc, "Accessibility Metro. Руководство оператора", size=14, bold=True, after=8)
    if title:
        centered(doc, title, size=16, bold=True, after=18)


def page_break(doc):
    doc.add_page_break()


def add_approval_page(doc):
    right(doc, "УТВЕРЖДАЮ")
    right(doc, "Заведующий кафедрой __________________")
    right(doc, "________________ / __________________")
    right(doc, "«_____» __________________ 2026 г.")
    spacer(doc, 90)
    centered(doc, "Мобильное приложение для построения маршрутов", size=15)
    centered(doc, "в Московском метрополитене с учетом параметров доступности", size=15, after=30)
    centered(doc, "Руководство оператора", size=16, bold=True, after=30)
    centered(doc, "ЛИСТ УТВЕРЖДЕНИЯ", size=16, bold=True)
    spacer(doc, 70)
    right(doc, "Студент")
    right(doc, "________________ / __________________")
    right(doc, "«_____» __________________ 2026 г.")
    right(doc, "Руководитель")
    right(doc, "________________ / __________________")
    right(doc, "«_____» __________________ 2026 г.")
    right(doc, "Нормоконтролер")
    right(doc, "________________ / __________________")
    right(doc, "«_____» __________________ 2026 г.")


def add_title_page(doc):
    centered(doc, "УТВЕРЖДЕН", size=14, bold=True)
    centered(doc, "Лист утверждения __________________________", size=14)
    spacer(doc, 100)
    centered(doc, "Мобильное приложение для построения маршрутов", size=15)
    centered(doc, "в Московском метрополитене с учетом параметров доступности", size=15, after=34)
    centered(doc, "Руководство оператора", size=16, bold=True, after=40)
    centered(doc, "Обозначение документа: __________________________", size=14, after=55)
    centered(doc, "Листов 13", size=14)


def add_annotation(doc):
    page_header(doc, "АННОТАЦИЯ")
    body(
        doc,
        "В данном программном документе приведено руководство оператора по применению и эксплуатации мобильного приложения Accessibility Metro, предназначенного для построения маршрутов в Московском метрополитене с учетом индивидуальных параметров доступности.",
    )
    body(
        doc,
        "Документ содержит сведения о назначении программы, условиях ее выполнения, последовательности работы с основными функциями и сообщениях, которые могут быть выведены оператору. Описаны первоначальная настройка профиля, выбор станций отправления и назначения, построение и просмотр маршрута, получение сведений о станциях, управление избранными маршрутами и изменение режима доступности.",
    )


def add_contents(doc):
    page_header(doc, "Содержание")
    rows = [
        ("Назначение программы", "4"),
        ("Условия выполнения программы", "5"),
        ("Выполнение программы", "6"),
        ("Сообщения оператору", "11"),
        ("Лист регистрации изменений", "13"),
    ]
    for title, page in rows:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(15.8))
        set_run_font(p.add_run(f"{title}"))
        set_run_font(p.add_run(f"\t{page}"))


def add_purpose(doc):
    page_header(doc, "Назначение программы")
    body(
        doc,
        "Программа представляет собой автономное мобильное приложение для устройств под управлением iOS, предназначенное для выбора и отображения маршрутов по линиям Московского метрополитена. В отличие от универсальных схем движения, приложение учитывает особенности передвижения пользователя и оценивает маршрут не только по числу станций, но и по совокупной сложности прохождения станций и пересадок.",
    )
    body(
        doc,
        "Оператор может выбрать один из четырех режимов: «Слепой / слабовидящий», «Колясочник», «Тяжело передвигаюсь» или «Нормально хожу». Для каждого режима используются собственные весовые коэффициенты, отражающие влияние лестниц, эскалаторов, лифтов, широких проходов, тактильной навигации, помощи персонала, сложности пересадок и перепада между платформой и вагоном.",
    )
    body(
        doc,
        "Основное назначение программы состоит в формировании персонализированного маршрута между выбранными станциями и предоставлении оператору последовательного описания движения. Программа отображает путь на интерактивной схеме метро, показывает количество станций и пересадок, рассчитывает условный показатель сложности и формирует пояснения по доступности станций.",
    )
    body(
        doc,
        "Приложение также предоставляет средства поиска станций, просмотра сведений об инфраструктуре, сохранения часто используемых направлений и последующего открытия избранных маршрутов. Справочные и пользовательские данные обрабатываются локально, поэтому для выполнения основных операций подключение к сети Интернет не требуется.",
    )


def add_conditions(doc):
    page_header(doc, "Условия выполнения программы")
    body(doc, "Для корректной работы программы необходимо выполнение следующих условий.")
    body(
        doc,
        "Аппаратные требования: приложение предназначено для смартфона iPhone. Устройство должно иметь сенсорный экран и достаточный объем свободной памяти для установки приложения и хранения небольшой локальной базы данных. Контрольный запуск выполнялся на симуляторе iPhone 14 Pro; проектом задано целевое семейство устройств iPhone.",
    )
    body(
        doc,
        "Программные требования: на устройстве должна быть установлена совместимая версия iOS. Текущая конфигурация проекта использует целевую версию iOS 26.5. Установка дополнительного серверного программного обеспечения, регистрация учетной записи и ввод персональных данных не требуются.",
    )
    body(
        doc,
        "Сетевые требования: программа не зависит от внешнего сервера и использует встроенный справочник станций, линий и переходов. Поиск, построение маршрута, просмотр карты, изменение профиля и работа с избранным доступны без подключения к Интернету.",
    )
    body(
        doc,
        "Требования к исходным данным: в комплект приложения должны входить корректно сформированные справочные данные о линиях, станциях, соседних связях и пересадках. При практическом использовании сведения о лифтах, лестницах, эскалаторах, широких проходах и других параметрах доступности должны быть предварительно проверены по официальным источникам.",
    )
    body(
        doc,
        "Ограничения: рассчитанный показатель является условной оценкой сложности, а не временем поездки. Программа не учитывает текущее закрытие станций, временный ремонт оборудования, фактическую загруженность переходов и оперативные изменения движения поездов.",
    )


def add_execution_start(doc):
    page_header(doc, "Выполнение программы")
    centered(doc, "Запуск программы", size=15, bold=True, after=12)
    body(
        doc,
        "Запуск приложения осуществляется стандартным для iOS способом: оператор нажимает значок Accessibility Metro на рабочем экране устройства. После запуска программа загружает встроенный справочник транспортной сети и открывает сохраненный пользовательский профиль и список избранных маршрутов из локального SQLite-хранилища.",
    )
    body(
        doc,
        "Если приложение запускается впервые и сохраненный профиль отсутствует, оператору отображается окно «Метро Москвы» с предложением «Выберите режим». Для продолжения необходимо выбрать один из доступных вариантов передвижения и нажать кнопку «Начать». Выбранный режим сохраняется локально и используется при всех последующих расчетах.",
    )
    centered(doc, "Выбор режима доступности", size=15, bold=True, after=12)
    body(
        doc,
        "Режим «Слепой / слабовидящий» повышает значение тактильной навигации и помощи персонала и учитывает сложность пересадок. Режим «Колясочник» отдает предпочтение станциям с лифтами и широкими проходами и назначает высокий штраф участкам с лестницами. Режим «Тяжело передвигаюсь» стремится уменьшить число ступеней и трудных переходов. Режим «Нормально хожу» строит путь без дополнительных профильных штрафов.",
    )
    body(
        doc,
        "После подтверждения первоначальной настройки открывается главное окно приложения. В нижней части расположена панель навигации с разделами «Карта», «Избранное» и «Профиль». По умолчанию активен раздел «Карта».",
    )


def add_execution_route_selection(doc):
    page_header(doc, "Выполнение программы")
    centered(doc, "Выбор станций", size=15, bold=True, after=12)
    body(
        doc,
        "В нижней части карты расположена панель выбора маршрута. Поле «Откуда» предназначено для задания станции отправления, поле «Куда» — для задания станции назначения. Между полями находится кнопка «Поменять местами», позволяющая обменять выбранные станции.",
    )
    body(
        doc,
        "После нажатия поля «Откуда» или «Куда» открывается интерфейс поиска. В строку «Станция» вводится полное название станции либо его часть. Результаты фильтруются по мере ввода. В каждой найденной строке отображаются название станции и соответствующая линия метро.",
    )
    body(
        doc,
        "Для быстрого назначения точки маршрута используются кнопки «От» и «До». Нажатие «От» устанавливает выбранную станцию как начальную, а нажатие «До» — как конечную. При обычном нажатии строки станции открывается подробная информация о ней.",
    )
    centered(doc, "Ввод данных", size=15, bold=True, after=12)
    body(
        doc,
        "Основными вводимыми оператором данными являются строка поискового запроса, выбранные станции отправления и назначения, режим доступности и команды управления избранными маршрутами. Ввод текста выполняется с помощью стандартной экранной клавиатуры iOS.",
    )
    body(
        doc,
        "Наименование станции допускается вводить без учета регистра. Для очистки непустой строки поиска используется кнопка с изображением крестика. Если строка пуста, программа выводит доступный список станций; при вводе текста список ограничивается совпадающими позициями.",
    )


def add_execution_route(doc):
    page_header(doc, "Выполнение программы")
    centered(doc, "Построение и просмотр маршрута", size=15, bold=True, after=12)
    body(
        doc,
        "После выбора обеих точек программа автоматически запускает расчет. Транспортная сеть представляется графом, вершинами которого являются станции, а ребрами — перегоны и пересадки. Для каждого ребра определяется стоимость, включающая базовую сложность перемещения и профильные штрафы, связанные с параметрами доступности.",
    )
    body(
        doc,
        "В результате выбирается достижимый путь с минимальной суммарной стоимостью для активного режима. Построенный маршрут выделяется на интерактивной карте, а в нижней панели появляется элемент «Маршрут» с количеством станций. Нажатие этого элемента открывает подробное описание.",
    )
    body(
        doc,
        "В окне «Маршрут» отображаются условная сложность, число пересадок и количество станций. Ниже приводится последовательность действий: начальная станция, участки следования по линиям, пересадки и конечная станция. Для участка указываются линия, количество станций и направление движения к соответствующей конечной станции линии.",
    )
    body(
        doc,
        "Если маршрут содержит больше шести сформированных шагов, в компактном представлении выводится сообщение «Еще N шагов». Для просмотра содержимого оператор может изменить высоту панели стандартным жестом протягивания вверх.",
    )
    centered(doc, "Управление выполнением", size=15, bold=True, after=12)
    bullet(doc, "Изменение направления. ", "Кнопка со стрелками меняет местами станции отправления и назначения, после чего маршрут пересчитывается автоматически.")
    bullet(doc, "Изменение профиля. ", "Выбор другого режима в разделе «Профиль» сохраняет новый профиль и немедленно перестраивает текущий маршрут.")
    bullet(doc, "Повторный выбор станции. ", "Нажатие поля «Откуда» или «Куда» открывает поиск и позволяет заменить соответствующую точку.")
    bullet(doc, "Перемещение по карте. ", "Схема поддерживает перетаскивание и масштабирование стандартными сенсорными жестами.")


def add_execution_features(doc):
    page_header(doc, "Выполнение программы")
    centered(doc, "Интерактивные операции", size=15, bold=True, after=12)
    body(doc, "Программа поддерживает следующие интерактивные операции:")
    bullet(doc, "Просмотр станции. ", "Нажатие обозначения станции на карте или строки результата поиска открывает карточку «Станция».")
    bullet(doc, "Назначение точки из карточки. ", "Кнопка «Отсюда» выбирает станцию как начальную, кнопка «Сюда» — как конечную.")
    bullet(doc, "Сохранение маршрута. ", "Кнопка со звездой в окне подробного маршрута записывает текущее направление в локальный список избранного.")
    bullet(doc, "Открытие избранного. ", "Нажатие сохраненной карточки восстанавливает начальную и конечную станции, выполняет расчет и открывает описание маршрута.")
    bullet(doc, "Удаление избранного. ", "Для удаления карточку следует сдвинуть влево и выбрать действие «Удалить».")
    bullet(doc, "Изменение профиля. ", "В разделе «Профиль» оператор выбирает режим «Плохо вижу», «На коляске», «Тяжело идти» или «Без ограничений».")
    centered(doc, "Просмотр информации о станции", size=15, bold=True, after=12)
    body(
        doc,
        "Карточка станции содержит название, линию и признак наличия пересадки. В блоке «Параметры станции» показывается наличие или отсутствие инфраструктурных характеристик. Блок «Инструкция для профиля» формируется с учетом активного режима и поясняет, какие особенности следует учитывать. В блоке «Соседние станции и пересадки» приводятся доступные связи.",
    )
    body(
        doc,
        "Параметры станции используются не только для справочного отображения, но и при вычислении стоимости маршрута. Поэтому после смены профиля рекомендации в карточке и оценка текущего пути могут измениться.",
    )


def add_execution_reference(doc):
    page_header(doc, "Выполнение программы")
    centered(doc, "Теоретический справочник", size=15, bold=True, after=12)
    body(doc, "В данном разделе приведены основные понятия, используемые в программе.")
    body(
        doc,
        "Граф транспортной сети — математическая модель метро, в которой станции представлены вершинами, а перегоны и переходы между станциями — ребрами.",
        bold_lead="Граф транспортной сети",
    )
    body(
        doc,
        "Маршрут — упорядоченная последовательность станций и соединений от выбранной начальной станции до станции назначения.",
        bold_lead="Маршрут",
    )
    body(
        doc,
        "Пересадка — связь между станциями разных линий, включаемая в маршрут как отдельная операция и получающая дополнительную стоимость.",
        bold_lead="Пересадка",
    )
    body(
        doc,
        "Профиль доступности — набор параметров, определяющий относительную значимость лифтов, лестниц, эскалаторов, широких проходов, тактильной навигации и других характеристик.",
        bold_lead="Профиль доступности",
    )
    body(
        doc,
        "Условная сложность — числовая оценка маршрута, получаемая суммированием базовой стоимости участков и профильных поправок. Значение служит для сравнения вариантов внутри программы и не является продолжительностью поездки.",
        bold_lead="Условная сложность",
    )
    body(
        doc,
        "Локальное хранилище — база данных SQLite внутри приложения, содержащая выбранный профиль и избранные маршруты. Справочник транспортной сети поставляется с приложением отдельно от пользовательских данных.",
        bold_lead="Локальное хранилище",
    )


def add_messages(doc):
    page_header(doc, "Сообщения оператору")
    body(doc, "В процессе работы программа может выводить следующие сообщения и состояния.")
    centered(doc, "Сообщения о результате построения", size=15, bold=True, after=8)
    bullet(doc, "«Маршрут построен по минимальной сложности, время игнорируется». ", "Расчет завершен, и найденный путь сформирован с учетом активного профиля.")
    bullet(doc, "«Это одна и та же станция». ", "Начальная и конечная точки совпадают; перемещение между разными станциями не требуется.")
    bullet(doc, "«Вы уже на месте». ", "Отображается в завершающем шаге, когда обе точки маршрута совпадают.")
    bullet(doc, "«Станция не найдена». ", "Одна из переданных в расчет станций отсутствует в справочнике.")
    bullet(doc, "«Маршрут строится только по линиям метро». ", "Выбранный объект не относится к основной сети линий, поддерживаемой текущей версией.")
    bullet(doc, "«Маршрут не найден». ", "Между выбранными станциями не удалось восстановить связный путь по имеющимся данным.")
    centered(doc, "Информационные состояния интерфейса", size=15, bold=True, after=8)
    bullet(doc, "«Выберите станцию». ", "Поле «Откуда» или «Куда» еще не заполнено.")
    bullet(doc, "«Нет избранных маршрутов». ", "В локальном хранилище отсутствуют сохраненные направления.")
    bullet(doc, "«Сохраните маршрут с карты». ", "Подсказка предлагает сначала построить маршрут, открыть его описание и нажать кнопку со звездой.")
    bullet(doc, "«Еще N шагов». ", "Полный маршрут содержит больше шагов, чем показано в компактной панели.")


def add_messages_storage(doc):
    page_header(doc, "Сообщения оператору")
    centered(doc, "Сообщения локального хранилища", size=15, bold=True, after=8)
    body(
        doc,
        "Ошибки локального хранения выводятся в разделе «Профиль» в виде выделенного текстового сообщения. Возможны следующие сообщения:",
    )
    bullet(doc, "«Не удалось открыть SQLite-хранилище». ", "База данных пользовательского профиля и избранных маршрутов не была открыта. Следует перезапустить приложение; при повторении ошибки требуется переустановка или проверка доступного места.")
    bullet(doc, "«SQLite prepare failed: ...». ", "Не удалось подготовить внутреннюю команду базы данных. Текст после двоеточия содержит техническое описание причины.")
    bullet(doc, "«SQLite execute failed: ...». ", "Внутренняя операция чтения, записи или удаления не выполнена. Текст после двоеточия содержит сообщение SQLite.")
    body(
        doc,
        "При возникновении ошибки хранения построение маршрута по встроенному справочнику может оставаться доступным, однако изменение профиля или сохранение избранного может не записаться между запусками. Для предотвращения потери настроек оператору следует завершить приложение, проверить наличие свободного места и повторить действие.",
    )
    body(
        doc,
        "Программа не запрашивает фамилию, номер телефона, адрес электронной почты или географическое положение. Системные разрешения на микрофон, камеру и уведомления для выполнения описанных функций не требуются.",
    )


def set_cell_margins(cell, value=60):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for side in ("top", "start", "bottom", "end"):
        node = tc_mar.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths):
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_layout = tbl_pr.find(qn("w:tblLayout"))
    if tbl_layout is None:
        tbl_layout = OxmlElement("w:tblLayout")
        tbl_pr.append(tbl_layout)
    tbl_layout.set(qn("w:type"), "fixed")
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for index, cell in enumerate(row.cells):
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            tc_w = cell._tc.get_or_add_tcPr().find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                cell._tc.get_or_add_tcPr().append(tc_w)
            tc_w.set(qn("w:w"), str(widths[index]))
            tc_w.set(qn("w:type"), "dxa")
            set_cell_margins(cell)


def format_table_cell(cell, text="", size=8, bold=False):
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(0)
    if text:
        set_run_font(p.add_run(text), size=size, bold=bold)


def add_registration_sheet(doc):
    page_header(doc)
    centered(doc, "Лист регистрации изменений", size=16, after=0)
    table = doc.add_table(rows=16, cols=10)
    table.style = "Table Grid"
    widths = [620, 760, 760, 660, 860, 900, 720, 1050, 690, 730]
    scale = CONTENT_WIDTH_DXA / sum(widths)
    widths = [round(value * scale) for value in widths]
    widths[-1] += CONTENT_WIDTH_DXA - sum(widths)
    set_table_geometry(table, widths)

    format_table_cell(table.cell(0, 0), "Изм.", size=8, bold=True)
    format_table_cell(table.cell(0, 1), "измененных", size=7.5, bold=True)
    format_table_cell(table.cell(0, 2), "замененных", size=7.5, bold=True)
    format_table_cell(table.cell(0, 3), "новых", size=7.5, bold=True)
    format_table_cell(table.cell(0, 4), "аннулированных", size=7.2, bold=True)
    format_table_cell(table.cell(0, 5), "Всего листов в докум.", size=7.2, bold=True)
    format_table_cell(table.cell(0, 6), "№ докум.", size=7.5, bold=True)
    format_table_cell(table.cell(0, 7), "Входящий № документа и дата", size=7.0, bold=True)
    format_table_cell(table.cell(0, 8), "Подп.", size=7.5, bold=True)
    format_table_cell(table.cell(0, 9), "Дата", size=7.5, bold=True)

    for row in table.rows:
        row.height = Cm(0.86)


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    configure_document(doc)

    add_approval_page(doc)
    start_numbered_section(doc)
    add_title_page(doc)
    page_break(doc)
    add_annotation(doc)
    page_break(doc)
    add_contents(doc)
    page_break(doc)
    add_purpose(doc)
    page_break(doc)
    add_conditions(doc)
    page_break(doc)
    add_execution_start(doc)
    page_break(doc)
    add_execution_route_selection(doc)
    page_break(doc)
    add_execution_route(doc)
    page_break(doc)
    add_execution_features(doc)
    page_break(doc)
    add_execution_reference(doc)
    page_break(doc)
    add_messages(doc)
    page_break(doc)
    add_messages_storage(doc)
    page_break(doc)
    add_registration_sheet(doc)

    doc.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    print(build())
