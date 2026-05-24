import Foundation

public final class RouteEngine: @unchecked Sendable {
    private let repository: MetroRepository

    public init(repository: MetroRepository = .shared) {
        self.repository = repository
    }

    public func buildRoute(from fromStationId: String, to toStationId: String, profile: UserProfile) -> MetroRouteResult {
        guard let from = repository.station(id: fromStationId), let to = repository.station(id: toStationId) else {
            return .empty("Станция не найдена")
        }
        guard isCoreMetroStation(from), isCoreMetroStation(to) else {
            return .empty("Маршрут строится только по линиям метро")
        }

        if fromStationId == toStationId {
            return MetroRouteResult(
                reachable: true,
                message: "Это одна и та же станция",
                totalCost: 0,
                transfersCount: 0,
                stationsCount: 1,
                stationIds: [fromStationId],
                steps: [
                    RouteStep(kind: .start, title: from.nameRu, subtitle: "Старт", lineId: from.lineId, cost: 0),
                    RouteStep(kind: .arrive, title: to.nameRu, subtitle: "Вы уже на месте", lineId: to.lineId, cost: 0)
                ]
            )
        }

        let routeStations = repository.stations.filter(isCoreMetroStation)
        var distance = Dictionary(uniqueKeysWithValues: routeStations.map { ($0.id, Double.greatestFiniteMagnitude) })
        var previous: [String: String] = [:]
        var previousEdge: [String: MetroConnection] = [:]
        var queue = Set(routeStations.map(\.id))
        distance[fromStationId] = 0

        while !queue.isEmpty {
            guard let current = queue.min(by: { (distance[$0] ?? .greatestFiniteMagnitude) < (distance[$1] ?? .greatestFiniteMagnitude) }) else {
                break
            }
            queue.remove(current)
            if current == toStationId { break }

            for edge in repository.connections(from: current) where queue.contains(edge.toStationId) {
                guard let target = repository.station(id: edge.toStationId) else { continue }
                let candidate = (distance[current] ?? .greatestFiniteMagnitude) + edgeCost(edge, target: target, profile: profile)
                if candidate < (distance[edge.toStationId] ?? .greatestFiniteMagnitude) {
                    distance[edge.toStationId] = candidate
                    previous[edge.toStationId] = current
                    previousEdge[edge.toStationId] = edge
                }
            }
        }

        guard previousEdge[toStationId] != nil else {
            return .empty("Маршрут не найден")
        }

        var path: [MetroConnection] = []
        var stationPath = [toStationId]
        var cursor = toStationId
        while let edge = previousEdge[cursor], let prev = previous[cursor] {
            path.append(edge)
            stationPath.append(prev)
            cursor = prev
        }
        path.reverse()
        stationPath.reverse()

        return formatRoute(from: from, to: to, path: path, stationIds: stationPath, totalCost: distance[toStationId] ?? 0)
    }

    private func isCoreMetroStation(_ station: MetroStation) -> Bool {
        repository.line(id: station.lineId)?.isCoreMetro == true
    }

    private func edgeCost(_ edge: MetroConnection, target: MetroStation, profile: UserProfile) -> Double {
        if edge.isTransfer {
            return edge.baseCost + AccessibilityInstructionEngine.stationCost(target, profile: profile)
        }
        return edge.baseCost + AccessibilityInstructionEngine.stationCost(target, profile: profile) * 0.18
    }

    private func formatRoute(
        from: MetroStation,
        to: MetroStation,
        path: [MetroConnection],
        stationIds: [String],
        totalCost: Double
    ) -> MetroRouteResult {
        var steps = [
            RouteStep(kind: .start, title: from.nameRu, subtitle: "Старт", lineId: from.lineId, cost: 0)
        ]
        var transfers = 0
        var currentLine: String?
        var segmentStart = from.nameRu
        var segmentCost = 0.0

        for (index, edge) in path.enumerated() {
            guard
                let fromStation = repository.station(id: edge.fromStationId),
                let toStation = repository.station(id: edge.toStationId)
            else {
                continue
            }

            if edge.isTransfer {
                if let currentLine {
                    steps.append(rideStep(from: segmentStart, to: fromStation.nameRu, lineId: currentLine, cost: segmentCost))
                }
                steps.append(RouteStep(
                    kind: .transfer,
                    title: "\(fromStation.nameRu) -> \(toStation.nameRu)",
                    subtitle: transferSubtitle(to: toStation),
                    lineId: nil,
                    cost: edge.baseCost
                ))
                transfers += 1
                currentLine = nil
                segmentStart = toStation.nameRu
                segmentCost = 0
                continue
            }

            if currentLine == nil {
                currentLine = edge.lineId
                segmentStart = fromStation.nameRu
            }
            segmentCost += edge.baseCost
            if index == path.count - 1, let currentLine {
                steps.append(rideStep(from: segmentStart, to: toStation.nameRu, lineId: currentLine, cost: segmentCost))
            }
        }

        steps.append(RouteStep(kind: .arrive, title: to.nameRu, subtitle: "Финиш", lineId: to.lineId, cost: 0))
        return MetroRouteResult(
            reachable: true,
            message: "Маршрут построен по минимальной сложности, время игнорируется",
            totalCost: totalCost,
            transfersCount: transfers,
            stationsCount: stationIds.count,
            stationIds: stationIds,
            steps: steps
        )
    }

    private func rideStep(from: String, to: String, lineId: String, cost: Double) -> RouteStep {
        let lineName = repository.line(id: lineId)?.nameRu ?? lineId
        let direction = directionTitle(lineId: lineId, from: from, to: to)
        let stations = stationsCountTitle(lineId: lineId, from: from, to: to)
        let details = [lineName, stations, direction].compactMap(\.self).joined(separator: " · ")
        return RouteStep(
            kind: .ride,
            title: "\(from) -> \(to)",
            subtitle: details,
            lineId: lineId,
            cost: cost
        )
    }

    private func transferSubtitle(to station: MetroStation) -> String {
        let lineName = repository.line(id: station.lineId)?.nameRu ?? station.lineId
        return "Пересадка на \(lineName), учитываем доступность"
    }

    private func directionTitle(lineId: String, from: String, to: String) -> String? {
        let lineStations = repository.lineStations(lineId)
        guard
            let fromIndex = lineStations.firstIndex(where: { $0.nameRu == from }),
            let toIndex = lineStations.firstIndex(where: { $0.nameRu == to })
        else {
            return nil
        }
        let terminal = toIndex >= fromIndex ? lineStations.last : lineStations.first
        guard let terminal else { return nil }
        return "в сторону \(terminal.nameRu)"
    }

    private func stationsCountTitle(lineId: String, from: String, to: String) -> String? {
        let lineStations = repository.lineStations(lineId)
        guard
            let fromIndex = lineStations.firstIndex(where: { $0.nameRu == from }),
            let toIndex = lineStations.firstIndex(where: { $0.nameRu == to })
        else {
            return nil
        }
        let count = abs(toIndex - fromIndex)
        guard count > 0 else { return nil }
        return "\(count) \(stationWord(for: count))"
    }

    private func stationWord(for count: Int) -> String {
        let lastTwo = count % 100
        if (11...14).contains(lastTwo) {
            return "станций"
        }
        switch count % 10 {
        case 1:
            return "станция"
        case 2...4:
            return "станции"
        default:
            return "станций"
        }
    }
}
