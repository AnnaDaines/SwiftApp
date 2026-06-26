from __future__ import annotations

from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont, ImageFilter


ROOT = Path("/Users/annadaines/Desktop/IOS/AccesabilityMetro")
OUT = ROOT / "artifacts" / "architecture_poster.png"


def font(path: str, size: int):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


TITLE = font("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 48)
SUBTITLE = font("/System/Library/Fonts/Supplemental/Arial.ttf", 25)
SECTION = font("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 24)
CARD_TITLE = font("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 28)
CARD_TEXT = font("/System/Library/Fonts/Supplemental/Arial.ttf", 17)
LEGEND = font("/System/Library/Fonts/Supplemental/Arial.ttf", 21)


COLORS = {
    "bg": "#f5f7fb",
    "ink": "#172033",
    "muted": "#52627b",
    "panel": "#ffffff",
    "ui_fill": "#fff5e8",
    "ui_stroke": "#f59e0b",
    "state_fill": "#edf4ff",
    "state_stroke": "#3b82f6",
    "logic_fill": "#edfcf3",
    "logic_stroke": "#10b981",
    "data_fill": "#f6f1ff",
    "data_stroke": "#8b5cf6",
    "storage_fill": "#fff0f0",
    "storage_stroke": "#ef4444",
    "line": "#8fa0b8",
}


def rounded_shadow(base: Image.Image, rect, radius=28, fill="#fff", outline="#d9e2ee"):
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    x1, y1, x2, y2 = rect
    sd.rounded_rectangle((x1 + 10, y1 + 12, x2 + 10, y2 + 12), radius=radius, fill="#dbe3ef")
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    base.alpha_composite(shadow)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle(rect, radius=radius, fill=fill, outline=outline, width=3)


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, width: int) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    out: list[str] = []
    cur = words[0]
    for w in words[1:]:
        cand = f"{cur} {w}"
        bbox = draw.textbbox((0, 0), cand, font=fnt)
        if bbox[2] - bbox[0] <= width:
            cur = cand
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    return out


def card(img: Image.Image, rect, title: str, lines: list[str], *, fill: str, stroke: str):
    rounded_shadow(img, rect, radius=24, fill=fill, outline=stroke)
    d = ImageDraw.Draw(img)
    x1, y1, x2, _ = rect
    d.text((x1 + 22, y1 + 18), title, font=CARD_TITLE, fill=COLORS["ink"])
    y = y1 + 62
    width = x2 - x1 - 44
    for line in lines:
        for row in wrap(d, line, CARD_TEXT, width):
            d.text((x1 + 22, y), row, font=CARD_TEXT, fill="#36465f")
            y += 28
        y += 2


def section_label(d: ImageDraw.ImageDraw, x: int, y: int, text: str):
    d.rounded_rectangle((x, y, x + 220, y + 44), radius=18, fill="#ffffff", outline="#d7e0ea", width=2)
    d.text((x + 16, y + 9), text, font=SECTION, fill=COLORS["ink"])


def arrow(d: ImageDraw.ImageDraw, start, end, color, width=5):
    d.line((start, end), fill=color, width=width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    size = 16
    for delta in (math.pi / 7, -math.pi / 7):
        x = end[0] - size * math.cos(angle + delta)
        y = end[1] - size * math.sin(angle + delta)
        d.line((end, (x, y)), fill=color, width=width)


def legend_item(d: ImageDraw.ImageDraw, x: int, y: int, fill: str, stroke: str, text: str):
    d.rounded_rectangle((x, y, x + 28, y + 28), radius=8, fill=fill, outline=stroke, width=2)
    d.text((x + 40, y + 3), text, font=LEGEND, fill="#3a4962")


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (2200, 1400), COLORS["bg"])
    d = ImageDraw.Draw(img)

    # background
    d.ellipse((-220, -120, 520, 620), fill="#e8f0ff")
    d.ellipse((1650, -140, 2360, 560), fill="#efeaff")
    d.ellipse((1700, 1020, 2360, 1640), fill="#fff3de")

    d.text((110, 70), "Архитектура приложения Accessibility Metro", font=TITLE, fill=COLORS["ink"])
    d.text((112, 138), "Схема для защиты: модули приложения и связи между ними", font=SUBTITLE, fill=COLORS["muted"])

    # columns
    left_group = (90, 250, 640, 930)
    mid_group = (690, 250, 1310, 930)
    right_group = (1360, 250, 2110, 930)
    bottom_group = (90, 980, 2110, 1245)

    for rect in (left_group, mid_group, right_group, bottom_group):
        rounded_shadow(img, rect, radius=34, fill="#fcfdff", outline="#dce5ef")

    section_label(d, 110, 225, "UI слой")
    section_label(d, 710, 225, "Состояние и логика")
    section_label(d, 1380, 225, "Данные и хранение")
    section_label(d, 110, 955, "Связи модулей")

    # UI
    card(
        img,
        (130, 320, 600, 520),
        "SwiftUI экраны",
        [
            "MapScreen, FavoritesScreen, ProfileScreen",
            "OnboardingView, SearchScreen, StationDetailsView",
            "Показывают маршрут, карту и параметры станции",
        ],
        fill=COLORS["ui_fill"],
        stroke=COLORS["ui_stroke"],
    )
    card(
        img,
        (130, 575, 600, 790),
        "UI-компоненты",
        [
            "RouteSelectorPanel, RouteSummaryPanel, RouteStepRow",
            "MetroInfoSection, FavoriteRouteCard",
            "Переиспользуются внутри экранов",
        ],
        fill=COLORS["ui_fill"],
        stroke=COLORS["ui_stroke"],
    )

    # middle
    card(
        img,
        (720, 300, 1280, 520),
        "MetroAppStore",
        [
            "Центральное состояние приложения",
            "Хранит станции, маршрут, профиль, избранное",
            "Связывает UI, RouteEngine, Repository и SQLite",
        ],
        fill=COLORS["state_fill"],
        stroke=COLORS["state_stroke"],
    )
    card(
        img,
        (720, 580, 980, 810),
        "RouteEngine",
        [
            "Строит маршрут по графу метро",
            "Использует MetroRepository",
            "Считает стоимость через Accessibility",
        ],
        fill=COLORS["logic_fill"],
        stroke=COLORS["logic_stroke"],
    )
    card(
        img,
        (1020, 580, 1280, 810),
        "AccessibilityEngine",
        [
            "Вычисляет stationCost",
            "Оценивает лифты, лестницы, пересадки",
            "Генерирует подсказки по профилю",
        ],
        fill=COLORS["logic_fill"],
        stroke=COLORS["logic_stroke"],
    )

    # right
    card(
        img,
        (1400, 300, 1820, 540),
        "MetroRepository",
        [
            "Хранит линии, станции и переходы в памяти",
            "Даёт поиск, station(id), line(id), connections(from)",
            "Формирует индексы и таблицу смежности",
        ],
        fill=COLORS["data_fill"],
        stroke=COLORS["data_stroke"],
    )
    card(
        img,
        (1860, 300, 2065, 540),
        "JSON ресурсы",
        [
            "metro.ru.json",
            "metro_schematic_points.json",
            "fallback MetroSeed",
        ],
        fill=COLORS["data_fill"],
        stroke=COLORS["data_stroke"],
    )
    card(
        img,
        (1400, 610, 1655, 810),
        "MetroDatabase / SQLite",
        [
            "Хранит profile",
            "Хранит favorite_routes",
            "Сохраняет только пользовательские данные",
        ],
        fill=COLORS["storage_fill"],
        stroke=COLORS["storage_stroke"],
    )
    card(
        img,
        (1700, 610, 2065, 810),
        "MetroMapRenderModel",
        [
            "Подготавливает схему метро к отрисовке",
            "Использует данные Repository",
            "Использует schematic_points для карты",
        ],
        fill=COLORS["logic_fill"],
        stroke=COLORS["logic_stroke"],
    )

    # arrows between modules
    arrow(d, (600, 420), (720, 420), COLORS["ui_stroke"], 6)

    arrow(d, (600, 690), (720, 450), COLORS["ui_stroke"], 6)

    arrow(d, (1000, 520), (1000, 580), COLORS["state_stroke"], 6)

    arrow(d, (1130, 520), (1130, 580), COLORS["state_stroke"], 6)

    arrow(d, (1280, 410), (1400, 410), COLORS["state_stroke"], 6)

    arrow(d, (980, 690), (1020, 690), COLORS["logic_stroke"], 6)

    arrow(d, (980, 640), (1400, 470), COLORS["logic_stroke"], 6)

    arrow(d, (1280, 725), (1400, 710), COLORS["logic_stroke"], 6)

    arrow(d, (1820, 420), (1860, 420), COLORS["data_stroke"], 6)

    arrow(d, (1820, 500), (1700, 650), COLORS["logic_stroke"], 6)

    arrow(d, (1930, 540), (1880, 610), COLORS["logic_stroke"], 6)

    arrow(d, (720, 470), (600, 470), COLORS["state_stroke"], 5)

    # bottom explanations
    bottom_x = 125
    y = 1025
    d.text((bottom_x, y), "Какие модули нужно соединить на схеме:", font=CARD_TITLE, fill=COLORS["ink"])
    connection_lines = [
        "1. SwiftUI экраны -> MetroAppStore: UI отправляет действия и получает состояние.",
        "2. UI-компоненты -> SwiftUI экраны: экраны собираются из переиспользуемых компонентов.",
        "3. MetroAppStore -> RouteEngine: при выборе станций запускается построение маршрута.",
        "4. RouteEngine -> AccessibilityEngine: стоимость пути считается с учетом доступности.",
        "5. RouteEngine -> MetroRepository: алгоритм использует станции, линии и переходы.",
        "6. MetroAppStore <-> MetroDatabase: профиль и избранные маршруты сохраняются локально.",
        "7. MetroAppStore -> MetroRepository: поиск, станции и линии читаются из репозитория.",
        "8. MetroRepository -> JSON ресурсы: справочник строится из встроенных данных.",
        "9. MetroMapRenderModel -> MetroRepository и schematic_points: карта получает данные для отрисовки.",
    ]
    y += 55
    for line in connection_lines:
        d.text((bottom_x, y), line, font=CARD_TEXT, fill="#334155")
        y += 30

    # legend
    legend_y = 1295
    legend_item(d, 110, legend_y, COLORS["ui_fill"], COLORS["ui_stroke"], "Интерфейс")
    legend_item(d, 430, legend_y, COLORS["state_fill"], COLORS["state_stroke"], "Состояние приложения")
    legend_item(d, 850, legend_y, COLORS["logic_fill"], COLORS["logic_stroke"], "Бизнес-логика")
    legend_item(d, 1260, legend_y, COLORS["data_fill"], COLORS["data_stroke"], "Справочные данные")
    legend_item(d, 1665, legend_y, COLORS["storage_fill"], COLORS["storage_stroke"], "Локальное хранилище")

    img.convert("RGB").save(OUT, quality=95)
    print(OUT)


if __name__ == "__main__":
    main()
