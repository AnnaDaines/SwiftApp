# Архитектура Accessibility Metro

Ниже компактная схема приложения: кто за что отвечает и как идут данные.

```mermaid
flowchart LR
    classDef app fill:#e9f2ff,stroke:#3b82f6,stroke-width:1.5px,color:#102a43;
    classDef ui fill:#fff4e6,stroke:#f59e0b,stroke-width:1.5px,color:#4a2f00;
    classDef domain fill:#ecfdf3,stroke:#10b981,stroke-width:1.5px,color:#073b2a;
    classDef data fill:#f5f3ff,stroke:#8b5cf6,stroke-width:1.5px,color:#2e1065;
    classDef storage fill:#fef2f2,stroke:#ef4444,stroke-width:1.5px,color:#571313;
    classDef support fill:#f8fafc,stroke:#64748b,stroke-width:1.2px,color:#1f2937;

    subgraph APP["Точка входа"]
        A1["SwiftMetroApp<br/>запуск приложения"]:::app
        A2["MetroAppStore<br/>единое состояние приложения"]:::app
    end

    subgraph UI["UI слой"]
        U1["RootView<br/>переключает onboarding / main"]:::ui
        U2["Экраны<br/>Map / Search / Favorites / Profile / StationDetails"]:::ui
        U3["Компоненты<br/>панели, карточки, строки маршрута"]:::ui
    end

    subgraph DOMAIN["Бизнес-логика"]
        D1["RouteEngine<br/>строит маршрут по графу метро"]:::domain
        D2["AccessibilityInstructionEngine<br/>считает доступность и подсказки"]:::domain
        D3["MetroMapRenderModel<br/>готовит схему метро к отрисовке"]:::domain
    end

    subgraph DATA["Справочные данные"]
        R1["MetroRepository<br/>станции, линии, связи, поиск"]:::data
        R2["HHMetroSeedProvider<br/>загружает metro.ru.json"]:::data
        R3["MetroSeed<br/>fallback-данные, если JSON не загрузился"]:::data
        R4["metro_schematic_points.json<br/>опорные точки схемы"]:::data
    end

    subgraph STORAGE["Локальное хранение"]
        S1["MetroDatabase<br/>SQLite-обёртка"]:::storage
        S2["profile<br/>профиль доступности"]:::storage
        S3["favorite_routes<br/>избранные маршруты"]:::storage
    end

    subgraph SUPPORT["Сервисные блоки"]
        X1["OSLog / AppLog<br/>диагностика и perf-метки"]:::support
        X2["Design<br/>цвета, glass-style, accessibility ids"]:::support
    end

    A1 --> A2
    A2 --> U1
    U1 --> U2
    U2 --> U3

    U2 --> A2
    U3 --> A2

    A2 --> D1
    A2 --> D3
    D1 --> D2
    D1 --> R1
    D3 --> R1
    D3 --> R4

    A2 --> R1
    R1 --> R2
    R1 -. fallback .-> R3

    A2 <--> S1
    S1 --> S2
    S1 --> S3

    A1 -. logs .-> X1
    A2 -. logs .-> X1
    D1 -. logs .-> X1
    R2 -. logs .-> X1
    U2 -. style .-> X2
    U3 -. style .-> X2
```

## Что значит каждый блок

- `SwiftMetroApp`
  Точка входа. Поднимает приложение, прогревает поиск и передаёт `MetroAppStore` во всё дерево SwiftUI.

- `MetroAppStore`
  Центральный state-holder. Хранит выбранные станции, маршрут, профиль пользователя, избранное, ошибки хранения и активную вкладку.

- `RootView`
  Решает, что показывать: onboarding или основное приложение.

- `Экраны`
  Основные пользовательские сценарии: карта, поиск станций, избранное, профиль, экран станции.

- `Компоненты`
  Переиспользуемые части UI: панели маршрута, строки шагов, карточки избранного, секции информации.

- `RouteEngine`
  Ядро маршрутизации. Строит путь по графу станций и связей, учитывая accessibility-стоимость.

- `AccessibilityInstructionEngine`
  Превращает признаки станции в:
  1. стоимость для алгоритма маршрута
  2. текстовые инструкции на экране станции

- `MetroMapRenderModel`
  Собирает визуальную модель карты: координаты, линии, узлы, сглаживание и подписи для схемы.

- `MetroRepository`
  Главный справочник приложения в памяти. Даёт доступ к станциям, линиям, пересадкам и поиску.

- `HHMetroSeedProvider`
  Загружает реальные данные метро из `metro.ru.json`, нормализует их и строит `MetroSeed`.

- `MetroSeed`
  Резервный набор данных, если внешний JSON не загрузился.

- `metro_schematic_points.json`
  Отдельный ресурс только для красивой схемы карты: где должны лежать точки и линии на холсте.

- `MetroDatabase`
  Локальная SQLite-обёртка. Сохраняет только пользовательские данные, не справочник метро.

- `profile`
  Профиль доступности: тип пользователя, веса признаков, флаг прохождения onboarding.

- `favorite_routes`
  Избранные маршруты, которые пользователь сохранил.

- `OSLog / AppLog`
  Диагностика, события UI, маршрутизация, хранилище и метки производительности.

- `Design`
  Цвета, glass-стили, идентификаторы доступности и общие UI-константы.

## Как читать схему

- Синие блоки: запуск и состояние приложения.
- Оранжевые блоки: интерфейс.
- Зелёные блоки: логика.
- Фиолетовые блоки: справочные данные метро.
- Красные блоки: локальное хранение пользователя.
- Серые блоки: сервисные части, которые поддерживают остальные слои.

## Главный поток данных

1. `SwiftMetroApp` создаёт `MetroAppStore`.
2. `MetroAppStore` берёт справочник из `MetroRepository` и пользовательские данные из `MetroDatabase`.
3. Экраны читают state из `MetroAppStore` и отправляют туда действия пользователя.
4. При выборе станций `MetroAppStore` вызывает `RouteEngine`.
5. `RouteEngine` использует `MetroRepository` и `AccessibilityInstructionEngine`, чтобы построить маршрут.
6. Карта рендерится через `MetroMapRenderModel` на базе станций, связей и схемных точек.

