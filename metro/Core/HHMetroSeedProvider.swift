import Foundation
import OSLog

public enum HHMetroSeedProvider {
    public static func loadBundledSeed() -> MetroSeed {
        do {
            let url = resourceBundle.url(forResource: "metro.ru", withExtension: "json")
            guard let url else {
                AppLog.seed.warning("Bundled metro.ru.json missing, using fallback seed")
                return .moscow
            }
            let data = try Data(contentsOf: url)
            let cities = try JSONDecoder().decode([HHCity].self, from: data)
            guard let city = cities.first(where: { $0.id == "1" }) ?? cities.first else {
                AppLog.seed.warning("Bundled metro.ru.json has no cities, using fallback seed")
                return .moscow
            }
            return buildSeed(from: city)
        } catch {
            AppLog.seed.warning("Bundled metro seed failed: \(error.localizedDescription, privacy: .public). Using fallback seed")
            return .moscow
        }
    }

    private static var resourceBundle: Bundle {
        #if SWIFT_PACKAGE
        Bundle.module
        #else
        let bundle = Bundle(for: BundleToken.self)
        return bundle.url(forResource: "metro.ru", withExtension: "json") == nil ? .main : bundle
        #endif
    }

    private static func buildSeed(from city: HHCity) -> MetroSeed {
        let lines = city.lines.enumerated().map { index, line in
            MetroLine(
                id: line.id,
                nameRu: line.name,
                nameEn: line.name,
                colorHex: "#\(line.hexColor)",
                order: index
            )
        }

        let validCoordinates = city.lines.flatMap(\.stations).filter(isValidCoordinate)
        let minProjectedX = validCoordinates.map { projectedX(lng: $0.lng) }.min() ?? 0
        let maxProjectedX = validCoordinates.map { projectedX(lng: $0.lng) }.max() ?? 1
        let minLat = validCoordinates.map(\.lat).min() ?? 55.3
        let maxLat = validCoordinates.map(\.lat).max() ?? 56.0
        let mapWidth = 2_200.0
        let mapHeight = 1_360.0
        let margin = 130.0
        let xScale = (mapWidth - margin * 2) / max(0.001, maxProjectedX - minProjectedX)
        let yScale = (mapHeight - margin * 2) / max(0.001, maxLat - minLat)
        let scale = min(xScale, yScale)

        var stations: [MetroStation] = []
        for line in city.lines {
            let validLineStations = line.stations.filter(isValidCoordinate)
            for station in line.stations {
                let coordinate = correctedCoordinate(for: station, in: validLineStations)
                let x = margin + (projectedX(lng: coordinate.lng) - minProjectedX) * scale
                let y = margin + (maxLat - coordinate.lat) * scale
                stations.append(MetroStation(
                    id: station.id,
                    lineId: line.id,
                    nameRu: station.name,
                    nameEn: station.name,
                    x: x,
                    y: y,
                    order: station.order,
                    isInterchange: false,
                    accessibility: makeAccessibility(id: station.id, order: station.order, interchange: false)
                ))
            }
        }

        let interchangeIds = inferInterchangeIds(stations)
        stations = stations.map { station in
            MetroStation(
                id: station.id,
                lineId: station.lineId,
                nameRu: station.nameRu,
                nameEn: station.nameEn,
                x: station.x,
                y: station.y,
                order: station.order,
                isInterchange: interchangeIds.contains(station.id),
                accessibility: makeAccessibility(id: station.id, order: station.order, interchange: interchangeIds.contains(station.id))
            )
        }

        var connections: [MetroConnection] = []
        var connectionKeys: Set<String> = []
        for line in city.lines {
            let stationIds = orderedStations(for: line).map(\.id)
            addLineConnections(
                &connections,
                &connectionKeys,
                line.id,
                stationIds,
                closesLoop: isRingLine(line)
            )
        }
        addTransferConnections(&connections, &connectionKeys, stations: stations)
        return MetroSeed(lines: lines, stations: stations, connections: connections)
    }

    private static func orderedStations(for line: HHLine) -> [HHStation] {
        guard let stationOrder = stationOrderOverrides[line.id] else {
            return line.stations.sorted { $0.order < $1.order }
        }

        let orderByName = Dictionary(uniqueKeysWithValues: stationOrder.enumerated().map { index, name in
            (MetroStationNameNormalizer.normalize(name), index)
        })

        return line.stations.sorted { lhs, rhs in
            let lhsOrder = orderByName[MetroStationNameNormalizer.normalize(lhs.name)] ?? lhs.order + 10_000
            let rhsOrder = orderByName[MetroStationNameNormalizer.normalize(rhs.name)] ?? rhs.order + 10_000

            if lhsOrder == rhsOrder {
                return lhs.order < rhs.order
            }

            return lhsOrder < rhsOrder
        }
    }

    private static func correctedCoordinate(for station: HHStation, in validLineStations: [HHStation]) -> (lat: Double, lng: Double) {
        if isValidCoordinate(station) {
            return (station.lat, station.lng)
        }
        let before = validLineStations.last { $0.order < station.order }
        let after = validLineStations.first { $0.order > station.order }
        if let before, let after {
            return ((before.lat + after.lat) / 2, (before.lng + after.lng) / 2)
        }
        if let nearest = before ?? after ?? validLineStations.first {
            return (nearest.lat, nearest.lng)
        }
        return (55.75, 37.62)
    }

    private static func isValidCoordinate(_ station: HHStation) -> Bool {
        station.lat >= 55.3 && station.lat <= 56.05 && station.lng >= 36.95 && station.lng <= 38.35
    }

    private static func projectedX(lng: Double) -> Double {
        lng * cos(55.75 * .pi / 180)
    }

    private static func inferInterchangeIds(_ stations: [MetroStation]) -> Set<String> {
        var ids = Set<String>()
        for group in Dictionary(grouping: stations, by: { MetroStationNameNormalizer.normalize($0.nameRu) }).values where group.count > 1 {
            ids.formUnion(group.map(\.id))
        }
        for names in transferNameGroups {
            let normalized = Set(names.map(MetroStationNameNormalizer.normalize))
            let group = stations.filter { normalized.contains(MetroStationNameNormalizer.normalize($0.nameRu)) }
            if group.count > 1 {
                ids.formUnion(group.map(\.id))
            }
        }
        return ids
    }

    private static func addLineConnections(
        _ connections: inout [MetroConnection],
        _ connectionKeys: inout Set<String>,
        _ lineId: String,
        _ stationIds: [String],
        closesLoop: Bool = false
    ) {
        guard stationIds.count > 1 else { return }
        for index in 0..<(stationIds.count - 1) {
            addConnection(&connections, &connectionKeys, stationIds[index], stationIds[index + 1], lineId, 1.0, false)
        }

        if closesLoop {
            addConnection(&connections, &connectionKeys, stationIds[stationIds.count - 1], stationIds[0], lineId, 1.0, false)
        }
    }

    private static func isRingLine(_ line: HHLine) -> Bool {
        line.id == "5" ||
            line.id == "95" ||
            line.id == "97" ||
            line.name.localizedCaseInsensitiveContains("кольц")
    }

    private static func addTransferConnections(
        _ connections: inout [MetroConnection],
        _ connectionKeys: inout Set<String>,
        stations: [MetroStation]
    ) {
        let byName = Dictionary(grouping: stations, by: { MetroStationNameNormalizer.normalize($0.nameRu) })
        for group in byName.values where group.count > 1 {
            connectTransferGroup(&connections, &connectionKeys, group)
        }
        for names in transferNameGroups {
            let normalized = Set(names.map(MetroStationNameNormalizer.normalize))
            let group = stations.filter { normalized.contains(MetroStationNameNormalizer.normalize($0.nameRu)) }
            connectTransferGroup(&connections, &connectionKeys, group)
        }
    }

    private static func connectTransferGroup(
        _ connections: inout [MetroConnection],
        _ connectionKeys: inout Set<String>,
        _ stations: [MetroStation]
    ) {
        guard stations.count > 1 else { return }
        let ordered = stations.sorted { $0.lineId < $1.lineId }
        for startIndex in 0..<(ordered.count - 1) {
            for endIndex in (startIndex + 1)..<ordered.count {
                addConnection(&connections, &connectionKeys, ordered[startIndex].id, ordered[endIndex].id, "transfer", 0.2, true)
            }
        }
    }

    private static func addConnection(
        _ connections: inout [MetroConnection],
        _ connectionKeys: inout Set<String>,
        _ from: String,
        _ to: String,
        _ lineId: String,
        _ baseCost: Double,
        _ isTransfer: Bool
    ) {
        let forward = MetroConnection(fromStationId: from, toStationId: to, lineId: lineId, baseCost: baseCost, isTransfer: isTransfer)
        let backward = MetroConnection(fromStationId: to, toStationId: from, lineId: lineId, baseCost: baseCost, isTransfer: isTransfer)
        if connectionKeys.insert(connectionKey(for: forward)).inserted {
            connections.append(forward)
        }
        if connectionKeys.insert(connectionKey(for: backward)).inserted {
            connections.append(backward)
        }
    }

    private static func connectionKey(for connection: MetroConnection) -> String {
        "\(connection.fromStationId)|\(connection.toStationId)|\(connection.lineId)|\(connection.isTransfer)"
    }

}

private let transferNameGroups: [[String]] = [
    ["Охотный ряд", "Театральная", "Площадь Революции"],
    ["Библиотека им.Ленина", "Библиотека им. Ленина", "Александровский сад", "Арбатская", "Боровицкая"],
    ["Чистые пруды", "Тургеневская", "Сретенский бульвар"],
    ["Кузнецкий мост", "Лубянка"],
    ["Марксистская", "Таганская"],
    ["Площадь Ильича", "Римская"],
    ["Крестьянская застава", "Пролетарская"],
    ["Менделеевская", "Новослободская"],
    ["Пушкинская", "Тверская", "Чеховская"],
    ["Баррикадная", "Краснопресненская"],
    ["Деловой центр", "Деловой центр (Выставочная)", "Выставочная", "Международная"],
    ["Петровский парк", "Динамо"],
    ["Хорошёвская", "Полежаевская", "Хорошево"],
    ["Шелепиха", "Тестовская"],
    ["Нижегородская", "Нижегородская улица"],
    ["Петровско-Разумовская", "Петровско-Разумовская"],
    ["Электрозаводская", "Электрозаводская"],
    ["Авиамоторная", "Авиамоторная"],
    ["Рижская", "Рижская"],
    ["Курская", "Чкаловская"],
    ["Каширская", "Каширская"],
    ["ЗИЛ", "ЗИЛ"],
    ["Академическая", "Академическая"]
]

private let stationOrderOverrides: [String: [String]] = [
    "98": [
        "Электрозаводская",
        "Лефортово",
        "Авиамоторная",
        "Нижегородская",
        "Стахановская",
        "Окская",
        "Юго-Восточная",
        "Косино",
        "Улица Дмитриевского",
        "Лухмановская",
        "Некрасовка",
    ],
    "133": [
        "Деловой центр",
        "Парк Победы",
        "Минская",
        "Ломоносовский проспект",
        "Раменки",
        "Мичуринский проспект",
        "Озёрная",
        "Говорово",
        "Солнцево",
        "Боровское шоссе",
        "Новопеределкино",
        "Рассказовка",
        "Пыхтино",
        "Аэропорт Внуково",
    ],
]

private struct HHCity: Decodable {
    let id: String
    let name: String
    let lines: [HHLine]
}

private struct HHLine: Decodable {
    let id: String
    let hexColor: String
    let name: String
    let stations: [HHStation]

    enum CodingKeys: String, CodingKey {
        case id
        case hexColor = "hex_color"
        case name
        case stations
    }
}

private struct HHStation: Decodable {
    let id: String
    let name: String
    let lat: Double
    let lng: Double
    let order: Int
}

private final class BundleToken {}
