import Foundation

public struct StationSearchItem: Identifiable, Equatable, Sendable {
    public var id: String { station.id }
    public let station: MetroStation
    public let lineName: String
    public let lineColorHex: String
}

public final class MetroRepository: @unchecked Sendable {
    public static let shared = MetroRepository()

    public let lines: [MetroLine]
    public let stations: [MetroStation]
    public let connections: [MetroConnection]
    public let coreStations: [MetroStation]

    private let stationsById: [String: MetroStation]
    private let linesById: [String: MetroLine]
    private let adjacency: [String: [MetroConnection]]
    private let stationSearchEntries: [StationSearchEntry]
    private let coreStationSearchEntries: [StationSearchEntry]
    private let stationPrefixResults: [String: [StationSearchItem]]
    private let coreStationPrefixResults: [String: [StationSearchItem]]
    private let coreStationIds: Set<String>

    public init(seed: MetroSeed = HHMetroSeedProvider.loadBundledSeed()) {
        lines = seed.lines
        stations = seed.stations
        connections = seed.connections
        let stationMap = Dictionary(uniqueKeysWithValues: stations.map { ($0.id, $0) })
        let lineMap = Dictionary(uniqueKeysWithValues: lines.map { ($0.id, $0) })
        stationsById = stationMap
        linesById = lineMap
        adjacency = Dictionary(grouping: connections, by: \.fromStationId)
        let coreLineIds = Set(lines.filter(\.isCoreMetro).map(\.id))
        coreStations = stations.filter { coreLineIds.contains($0.lineId) }
        coreStationIds = Set(coreStations.map(\.id))
        stationSearchEntries = stations.map { Self.makeSearchEntry($0, linesById: lineMap) }
        coreStationSearchEntries = coreStations.map { Self.makeSearchEntry($0, linesById: lineMap) }
        stationPrefixResults = Self.makePrefixResults(from: stationSearchEntries)
        coreStationPrefixResults = Self.makePrefixResults(from: coreStationSearchEntries)
    }

    public func station(id: String) -> MetroStation? {
        stationsById[id]
    }

    public func line(id: String) -> MetroLine? {
        linesById[id]
    }

    public func lineStations(_ lineId: String) -> [MetroStation] {
        stations
            .filter { $0.lineId == lineId }
            .sorted { $0.order < $1.order }
    }

    public func connections(from stationId: String) -> [MetroConnection] {
        adjacency[stationId] ?? []
    }

    public func searchStations(_ query: String) -> [MetroStation] {
        searchItems(
            query,
            in: stationSearchEntries,
            prefixResults: stationPrefixResults,
            emptyResult: stationSearchEntries.map(\.item)
        ).map(\.station)
    }

    public func searchCoreStations(_ query: String) -> [MetroStation] {
        searchCoreStationItems(query).map(\.station)
    }

    public func searchCoreStationItems(_ query: String) -> [StationSearchItem] {
        searchItems(
            query,
            in: coreStationSearchEntries,
            prefixResults: coreStationPrefixResults,
            emptyResult: coreStationSearchEntries.map(\.item)
        )
    }

    public func preloadSearch() {
        _ = stationPrefixResults.count
        _ = coreStationPrefixResults.count
        _ = stationSearchEntries.count
        _ = coreStationSearchEntries.count
    }

    public func isCoreMetroStation(_ station: MetroStation) -> Bool {
        coreStationIds.contains(station.id)
    }

    private func searchItems(
        _ query: String,
        in entries: [StationSearchEntry],
        prefixResults: [String: [StationSearchItem]],
        emptyResult: [StationSearchItem]
    ) -> [StationSearchItem] {
        let normalized = Self.normalizedSearchText(query)
        guard !normalized.isEmpty else { return emptyResult }
        if let cached = prefixResults[normalized] {
            return cached
        }
        return entries.compactMap { entry in
            entry.searchText.contains(normalized) ? entry.item : nil
        }
    }

    private static func makeSearchEntry(
        _ station: MetroStation,
        linesById: [String: MetroLine]
    ) -> StationSearchEntry {
        let line = linesById[station.lineId]
        return StationSearchEntry(
            item: StationSearchItem(
                station: station,
                lineName: line?.nameRu ?? "",
                lineColorHex: line?.colorHex ?? "#111111"
            ),
            searchText: normalizedSearchText("\(station.nameRu) \(station.nameEn)")
        )
    }

    private static func makePrefixResults(from entries: [StationSearchEntry]) -> [String: [StationSearchItem]] {
        var result: [String: [StationSearchItem]] = [:]
        var seenByPrefix: [String: Set<String>] = [:]

        for entry in entries {
            for prefix in searchPrefixes(for: entry.searchText) {
                var seen = seenByPrefix[prefix, default: []]
                guard seen.insert(entry.item.id).inserted else { continue }
                seenByPrefix[prefix] = seen
                result[prefix, default: []].append(entry.item)
            }
        }

        return result
    }

    private static func searchPrefixes(for value: String) -> Set<String> {
        var result: Set<String> = []
        appendPrefixes(of: value, to: &result)

        for word in value.split(separator: " ") {
            appendPrefixes(of: String(word), to: &result)
        }

        return result
    }

    private static func appendPrefixes(of value: String, to result: inout Set<String>) {
        var current = ""
        for character in value where !character.isWhitespace || !current.isEmpty {
            current.append(character)
            let prefix = current.trimmingCharacters(in: .whitespacesAndNewlines)
            if !prefix.isEmpty {
                result.insert(prefix)
            }
        }
    }

    private static func normalizedSearchText(_ value: String) -> String {
        value
            .trimmingCharacters(in: .whitespacesAndNewlines)
            .folding(options: [.caseInsensitive, .diacriticInsensitive], locale: .current)
            .lowercased()
    }
}

private struct StationSearchEntry: Sendable {
    let item: StationSearchItem
    let searchText: String
}
