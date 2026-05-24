import SwiftUI

struct VisualStationNode: Identifiable {
    let id: String
    let title: String
    let stationIds: Set<String>
    let lineIds: [String]
    let point: CGPoint
    let representative: MetroStation
}

struct VisualStationMarker: Identifiable {
    let id: String
    let stationId: String
    let nodeId: String
    let title: String
    let lineId: String
    let lineIds: [String]
    let point: CGPoint
    let representative: MetroStation
    let drawsLabel: Bool
}

struct MetroMapEdge: Identifiable {
    let id: String
    let lineId: String
    let fromStationId: String
    let toStationId: String
    let start: CGPoint
    let end: CGPoint
    let control: CGPoint?
    let lineColorHex: String
    let isInterchange: Bool
}

struct MetroMapRenderModel {
    let visualNodes: [VisualStationNode]
    let stationMarkers: [VisualStationMarker]
    let pointByStationId: [String: CGPoint]
    let graphEdges: [MetroMapEdge]
    let backgroundBounds: CGRect
    let mapBounds: CGRect
    let coreBounds: CGRect
}

protocol MetroStationVisualGrouping {
    func visualKey(for station: MetroStation) -> String
}

struct DefaultMetroStationVisualGrouping: MetroStationVisualGrouping {
    func visualKey(for station: MetroStation) -> String {
        let normalized = MetroStationNameNormalizer.normalize(station.nameRu)

        if normalized == "смоленская" {
            return "\(normalized)|\(station.lineId)"
        }

        for group in visualTransferGroups where group.contains(normalized) {
            return group.sorted().joined(separator: "|")
        }

        return normalized
    }
}

struct MetroMapRenderModelBuilder {
    private let grouping: MetroStationVisualGrouping
    private let boundsPadding = CGSize(width: 120, height: 100)

    init(grouping: MetroStationVisualGrouping = DefaultMetroStationVisualGrouping()) {
        self.grouping = grouping
    }

    func build(
        lines: [MetroLine],
        stations: [MetroStation],
        connections: [MetroConnection]
    ) -> MetroMapRenderModel {
        let schematicLayout = MetroSchematicLayout(stations: stations)
        let nodes = makeNodes(from: stations, schematicLayout: schematicLayout)
        let stationMarkers = makeStationMarkers(
            from: nodes,
            stations: stations,
            schematicLayout: schematicLayout
        )
        let pointByStationId = makePointsByStationId(from: stationMarkers)
        let graphEdges = makeEdges(
            connections: connections,
            points: pointByStationId,
            lines: lines,
            stations: stations,
            schematicLayout: schematicLayout
        )
        let lineById = Dictionary(uniqueKeysWithValues: lines.map { ($0.id, $0) })
        let allPoints = nodes.map(\.point) + schematicLayout.backgroundBounds.corners

        let corePoints = nodes
            .filter { node in
                node.lineIds.contains { lineById[$0]?.isCoreMetro == true }
            }
            .map(\.point)

        return MetroMapRenderModel(
            visualNodes: nodes,
            stationMarkers: stationMarkers,
            pointByStationId: pointByStationId,
            graphEdges: graphEdges,
            backgroundBounds: schematicLayout.backgroundBounds,
            mapBounds: bounds(for: allPoints),
            coreBounds: bounds(for: corePoints.isEmpty ? allPoints : corePoints)
        )
    }

    private func makeNodes(
        from stations: [MetroStation],
        schematicLayout: MetroSchematicLayout
    ) -> [VisualStationNode] {
        let groups = Dictionary(grouping: stations, by: grouping.visualKey(for:))

        return groups.values
            .compactMap { makeNode(from: $0, schematicLayout: schematicLayout) }
            .sorted { $0.title < $1.title }
    }

    private func makeNode(
        from group: [MetroStation],
        schematicLayout: MetroSchematicLayout
    ) -> VisualStationNode? {
        guard !group.isEmpty else { return nil }

        let sorted = group.sorted(by: stationSort)

        guard let representative = sorted.first else { return nil }

        let point = schematicLayout.point(for: [representative])

        return VisualStationNode(
            id: makeStableNodeId(from: group),
            title: makeVisualTitle(from: sorted),
            stationIds: Set(group.map(\.id)),
            lineIds: Array(Set(group.map(\.lineId))).sorted(),
            point: point,
            representative: representative
        )
    }

    private func makeStationMarkers(
        from nodes: [VisualStationNode],
        stations: [MetroStation],
        schematicLayout: MetroSchematicLayout
    ) -> [VisualStationMarker] {
        let nodeByStationId = nodes.reduce(into: [String: VisualStationNode]()) { result, node in
            for stationId in node.stationIds {
                result[stationId] = node
            }
        }

        return stations.compactMap { station in
            guard let node = nodeByStationId[station.id] else {
                return nil
            }

            return VisualStationMarker(
                id: station.id,
                stationId: station.id,
                nodeId: node.id,
                title: node.title,
                lineId: station.lineId,
                lineIds: node.lineIds,
                point: schematicLayout.point(for: [station]),
                representative: station,
                drawsLabel: node.representative.id == station.id
            )
        }
    }

    private func stationSort(_ lhs: MetroStation, _ rhs: MetroStation) -> Bool {
        if lhs.nameRu == rhs.nameRu {
            return lhs.lineId < rhs.lineId
        }

        let lhsHasParentheses = lhs.nameRu.contains("(")
        let rhsHasParentheses = rhs.nameRu.contains("(")

        if lhsHasParentheses != rhsHasParentheses {
            return !lhsHasParentheses
        }

        return lhs.nameRu.count < rhs.nameRu.count
    }

    private func makeStableNodeId(from stations: [MetroStation]) -> String {
        stations
            .map(\.id)
            .sorted()
            .joined(separator: "|")
    }

    private func makeVisualTitle(from stations: [MetroStation]) -> String {
        if let station = stations.first(where: { !$0.nameRu.contains("(") }) {
            return station.nameRu
        }

        return stations[0].nameRu
    }

    private func makePointsByStationId(
        from stationMarkers: [VisualStationMarker]
    ) -> [String: CGPoint] {
        var result: [String: CGPoint] = [:]

        for marker in stationMarkers {
            result[marker.stationId] = marker.point
        }

        return result
    }

    private func makeEdges(
        connections: [MetroConnection],
        points: [String: CGPoint],
        lines: [MetroLine],
        stations: [MetroStation],
        schematicLayout: MetroSchematicLayout
    ) -> [MetroMapEdge] {
        let lineById = Dictionary(uniqueKeysWithValues: lines.map { ($0.id, $0) })

        var seenEdges: Set<String> = []
        var edges: [MetroMapEdge] = []

        for line in lines {
            let lineStations = stations.filter { $0.lineId == line.id }

            if let edgeStationPairs = schematicLayout.edgeStationPairs(
                for: line.id,
                stations: lineStations
            ) {
                for pair in edgeStationPairs {
                    appendEdge(
                        from: pair.from.id,
                        to: pair.to.id,
                        lineId: line.id,
                        lineColorHex: line.colorHex,
                        isInterchange: false,
                        points: points,
                        schematicLayout: schematicLayout,
                        seenEdges: &seenEdges,
                        edges: &edges
                    )
                }

                continue
            }

            let orderedStations = schematicLayout.orderedStations(
                for: line.id,
                stations: lineStations
            )

            guard orderedStations.count > 1 else { continue }

            for index in 0..<(orderedStations.count - 1) {
                appendEdge(
                    from: orderedStations[index].id,
                    to: orderedStations[index + 1].id,
                    lineId: line.id,
                    lineColorHex: line.colorHex,
                    isInterchange: false,
                    points: points,
                    schematicLayout: schematicLayout,
                    seenEdges: &seenEdges,
                    edges: &edges
                )
            }

            if line.isRingMetroLine,
               let firstStation = orderedStations.first,
               let lastStation = orderedStations.last {
                appendEdge(
                    from: lastStation.id,
                    to: firstStation.id,
                    lineId: line.id,
                    lineColorHex: line.colorHex,
                    isInterchange: false,
                    points: points,
                    schematicLayout: schematicLayout,
                    seenEdges: &seenEdges,
                    edges: &edges
                )
            }
        }

        for connection in connections where connection.isTransfer {
            guard
                let start = points[connection.fromStationId],
                let end = points[connection.toStationId],
                start != end
            else {
                continue
            }

            let edgeId = makeEdgeId(for: connection)

            guard !seenEdges.contains(edgeId) else {
                continue
            }

            seenEdges.insert(edgeId)

            edges.append(
                MetroMapEdge(
                    id: edgeId,
                    lineId: connection.lineId,
                    fromStationId: connection.fromStationId,
                    toStationId: connection.toStationId,
                    start: start,
                    end: end,
                    control: schematicLayout.controlPoint(
                        for: connection
                    ),
                    lineColorHex: lineById[connection.lineId]?.colorHex ?? "#888888",
                    isInterchange: connection.isTransfer
                )
            )
        }

        return edges
    }

    private func appendEdge(
        from fromStationId: String,
        to toStationId: String,
        lineId: String,
        lineColorHex: String,
        isInterchange: Bool,
        points: [String: CGPoint],
        schematicLayout: MetroSchematicLayout,
        seenEdges: inout Set<String>,
        edges: inout [MetroMapEdge]
    ) {
        guard
            let start = points[fromStationId],
            let end = points[toStationId],
            start != end
        else {
            return
        }

        let edgeId = makeEdgeId(from: fromStationId, to: toStationId, lineId: lineId)

        guard !seenEdges.contains(edgeId) else {
            return
        }

        seenEdges.insert(edgeId)

        edges.append(
            MetroMapEdge(
                id: edgeId,
                lineId: lineId,
                fromStationId: fromStationId,
                toStationId: toStationId,
                start: start,
                end: end,
                control: schematicLayout.controlPoint(
                    lineId: lineId,
                    fromStationId: fromStationId,
                    toStationId: toStationId
                ),
                lineColorHex: lineColorHex,
                isInterchange: isInterchange
            )
        )
    }

    private func makeEdgeId(for connection: MetroConnection) -> String {
        makeEdgeId(
            from: connection.fromStationId,
            to: connection.toStationId,
            lineId: connection.lineId
        )
    }

    private func makeEdgeId(
        from fromStationId: String,
        to toStationId: String,
        lineId: String
    ) -> String {
        let stationKey = [
            fromStationId,
            toStationId
        ]
            .sorted()
            .joined(separator: "|")

        return "\(lineId)|\(stationKey)"
    }

    private func bounds(for points: [CGPoint]) -> CGRect {
        guard let first = points.first else {
            return CGRect(x: 0, y: 0, width: 1, height: 1)
        }

        let rect = points.dropFirst().reduce(
            CGRect(x: first.x, y: first.y, width: 1, height: 1)
        ) { currentRect, point in
            currentRect.union(
                CGRect(x: point.x, y: point.y, width: 1, height: 1)
            )
        }

        return rect.insetBy(
            dx: -boundsPadding.width,
            dy: -boundsPadding.height
        )
    }
}

private struct MetroSchematicLayout {
    private let center: CGPoint
    private let pointByStationId: [String: CGPoint]
    private let ringPointByStationId: [String: CGPoint]
    private let ringAngleByStationId: [String: Double]
    private let ringRadiusByLineId: [String: Double]

    private static let ringRadii: [String: Double] = [
        "5": 138,
        "97": 322,
        "95": 442,
    ]

    private static let ringLinePriority = ["5", "97", "95"]
    private static let innerSourceRadius = 52.0
    private static let gridAngleStep = Double.pi / 6
    private static let outerRadialScale = 1.42
    private static let lineAngleBias: [String: Double] = [
        "2": -Double.pi / 3,
        "3": Double.pi / 3,
        "4": -Double.pi / 3,
        "10": Double.pi / 6,
        "98": -Double.pi / 2,
        "137": -Double.pi / 6,
    ]
    private static let lineLaneOffset: [String: Double] = [
        "3": 12,
    ]
    private static let reference = MetroSchematicReference.load()
    private static let backgroundBounds = CGRect(x: 30, y: -140, width: 1320, height: 1900)

    init(stations: [MetroStation]) {
        let referencePoints = Self.reference.stationPoints
        let ringReferencePoints = stations
            .filter { $0.lineId == "5" }
            .compactMap { referencePoints[$0.id] }
        let ringStations = stations.filter { $0.lineId == "5" }

        let layoutCenter = if !ringReferencePoints.isEmpty {
            Self.averagePoint(for: ringReferencePoints)
        } else {
            Self.averagePoint(for: ringStations.isEmpty ? stations : ringStations)
        }
        center = layoutCenter

        var pointByStationId: [String: CGPoint] = [:]
        var ringPointByStationId: [String: CGPoint] = [:]
        var ringAngleByStationId: [String: Double] = [:]
        var ringRadiusByLineId = Self.ringRadii

        for lineId in Self.ringLinePriority {
            let points = stations
                .filter { $0.lineId == lineId }
                .compactMap { referencePoints[$0.id] }

            guard !points.isEmpty else { continue }

            ringRadiusByLineId[lineId] = points
                .map { hypot($0.x - layoutCenter.x, $0.y - layoutCenter.y) }
                .reduce(0, +) / Double(points.count)
        }

        for station in stations {
            let sourcePoint = CGPoint(x: station.x, y: station.y)

            if let referencePoint = referencePoints[station.id] {
                let alignedPoint = Self.lineAlignedPoint(
                    referencePoint,
                    lineId: station.lineId,
                    reference: Self.reference
                )

                if Self.ringRadii[station.lineId] != nil {
                    ringAngleByStationId[station.id] = Self.angle(from: layoutCenter, to: alignedPoint)
                    ringPointByStationId[station.id] = alignedPoint
                }

                pointByStationId[station.id] = alignedPoint
                continue
            }

            let angle = Self.angle(from: layoutCenter, to: sourcePoint)

            guard let radius = ringRadiusByLineId[station.lineId] else {
                pointByStationId[station.id] = Self.radialGridPoint(
                    sourcePoint,
                    center: layoutCenter,
                    lineId: station.lineId
                )
                continue
            }

            ringAngleByStationId[station.id] = angle
            let ringPoint = CGPoint(
                x: layoutCenter.x + cos(angle) * radius,
                y: layoutCenter.y + sin(angle) * radius
            )
            ringPointByStationId[station.id] = ringPoint
            pointByStationId[station.id] = ringPoint
        }

        self.pointByStationId = pointByStationId
        self.ringPointByStationId = ringPointByStationId
        self.ringAngleByStationId = ringAngleByStationId
        self.ringRadiusByLineId = ringRadiusByLineId
    }

    var backgroundBounds: CGRect {
        Self.backgroundBounds
    }

    func point(for stations: [MetroStation]) -> CGPoint {
        for lineId in Self.ringLinePriority {
            if let station = stations.first(where: { $0.lineId == lineId }),
               let point = ringPointByStationId[station.id] {
                return point
            }
        }

        let points = stations.compactMap { pointByStationId[$0.id] }
        return Self.averagePoint(for: points.isEmpty ? stations.map { CGPoint(x: $0.x, y: $0.y) } : points)
    }

    func orderedStations(
        for lineId: String,
        stations: [MetroStation]
    ) -> [MetroStation] {
        guard let referenceOrder = Self.reference.lineStationOrder[lineId] else {
            return stations.sorted { $0.order < $1.order }
        }

        let stationById = Dictionary(uniqueKeysWithValues: stations.map { ($0.id, $0) })
        let ordered = referenceOrder.compactMap { stationById[$0] }
        let orderedIds = Set(ordered.map(\.id))
        let remaining = stations
            .filter { !orderedIds.contains($0.id) }
            .sorted { $0.order < $1.order }

        return ordered + remaining
    }

    func edgeStationPairs(
        for lineId: String,
        stations: [MetroStation]
    ) -> [(from: MetroStation, to: MetroStation)]? {
        guard let edgeIds = Self.reference.lineEdgeOverrides[lineId] else {
            return nil
        }

        let stationById = Dictionary(uniqueKeysWithValues: stations.map { ($0.id, $0) })

        return edgeIds.compactMap { edgeId in
            guard edgeId.count == 2,
                  let from = stationById[edgeId[0]],
                  let to = stationById[edgeId[1]]
            else {
                return nil
            }

            return (from, to)
        }
    }

    func controlPoint(for connection: MetroConnection) -> CGPoint? {
        controlPoint(
            lineId: connection.lineId,
            fromStationId: connection.fromStationId,
            toStationId: connection.toStationId
        )
    }

    func controlPoint(
        lineId: String,
        fromStationId: String,
        toStationId: String
    ) -> CGPoint? {
        guard let radius = ringRadiusByLineId[lineId],
              let startAngle = ringAngleByStationId[fromStationId],
              let endAngle = ringAngleByStationId[toStationId]
        else {
            return nil
        }

        let delta = Self.normalizedAngleDelta(from: startAngle, to: endAngle)
        let midAngle = startAngle + delta / 2
        let controlRadius = radius / max(cos(abs(delta) / 2), 0.32)

        return CGPoint(
            x: center.x + cos(midAngle) * controlRadius,
            y: center.y + sin(midAngle) * controlRadius
        )
    }

    private static func radialGridPoint(
        _ point: CGPoint,
        center: CGPoint,
        lineId: String
    ) -> CGPoint {
        let dx = point.x - center.x
        let dy = point.y - center.y
        let distance = hypot(dx, dy)
        guard distance > 0.1 else { return center }

        let angle = snappedAngle(angle(from: center, to: point) + (lineAngleBias[lineId] ?? 0))
        let radius = schematicRadius(for: distance)
        let laneOffset = lineLaneOffset[lineId] ?? 0

        return CGPoint(
            x: center.x + cos(angle) * radius - sin(angle) * laneOffset,
            y: center.y + sin(angle) * radius + cos(angle) * laneOffset
        )
    }

    private static func schematicRadius(for sourceDistance: Double) -> Double {
        let innerScale = (ringRadii["5"] ?? 138) / innerSourceRadius

        if sourceDistance <= innerSourceRadius {
            return sourceDistance * innerScale
        }

        return (ringRadii["5"] ?? 138) +
            (sourceDistance - innerSourceRadius) * outerRadialScale
    }

    private static func averagePoint(for points: [CGPoint]) -> CGPoint {
        guard !points.isEmpty else {
            return CGPoint(x: 0, y: 0)
        }

        let count = Double(points.count)
        return CGPoint(
            x: points.map(\.x).reduce(0, +) / count,
            y: points.map(\.y).reduce(0, +) / count
        )
    }

    private static func averagePoint(for stations: [MetroStation]) -> CGPoint {
        averagePoint(for: stations.map { CGPoint(x: $0.x, y: $0.y) })
    }

    private static func angle(from center: CGPoint, to point: CGPoint) -> Double {
        atan2(point.y - center.y, point.x - center.x)
    }

    private static func snappedAngle(_ angle: Double) -> Double {
        (angle / gridAngleStep).rounded() * gridAngleStep
    }

    private static func lineAlignedPoint(
        _ point: CGPoint,
        lineId: String,
        reference: MetroSchematicReference
    ) -> CGPoint {
        guard let polylines = reference.linePaths[lineId] else {
            return point
        }

        var bestPoint = point
        var bestDistance = Double.greatestFiniteMagnitude

        for polyline in polylines {
            guard polyline.count > 1 else { continue }

            for index in 0..<(polyline.count - 1) {
                let candidate = closestPoint(
                    to: point,
                    onSegmentFrom: polyline[index],
                    to: polyline[index + 1]
                )
                let distance = hypot(point.x - candidate.x, point.y - candidate.y)

                if distance < bestDistance {
                    bestDistance = distance
                    bestPoint = candidate
                }
            }
        }

        return bestDistance > 0.5 ? bestPoint : point
    }

    private static func closestPoint(
        to point: CGPoint,
        onSegmentFrom start: CGPoint,
        to end: CGPoint
    ) -> CGPoint {
        let dx = end.x - start.x
        let dy = end.y - start.y
        let lengthSquared = dx * dx + dy * dy

        guard lengthSquared > 0 else {
            return start
        }

        let rawT = ((point.x - start.x) * dx + (point.y - start.y) * dy) / lengthSquared
        let t = min(max(rawT, 0), 1)

        return CGPoint(
            x: start.x + dx * t,
            y: start.y + dy * t
        )
    }

    private static func normalizedAngleDelta(
        from startAngle: Double,
        to endAngle: Double
    ) -> Double {
        var delta = endAngle - startAngle

        while delta > .pi {
            delta -= .pi * 2
        }

        while delta < -.pi {
            delta += .pi * 2
        }

        return delta
    }
}

private struct MetroSchematicReference: Decodable {
    let stationPoints: [String: CGPoint]
    let lineStationOrder: [String: [String]]
    let lineEdgeOverrides: [String: [[String]]]
    let linePaths: [String: [[CGPoint]]]

    private enum CodingKeys: String, CodingKey {
        case stationPoints
        case lineStationOrder
        case lineEdgeOverrides
        case linePaths
    }

    init(
        stationPoints: [String: CGPoint] = [:],
        lineStationOrder: [String: [String]] = [:],
        lineEdgeOverrides: [String: [[String]]] = [:],
        linePaths: [String: [[CGPoint]]] = [:]
    ) {
        self.stationPoints = stationPoints
        self.lineStationOrder = lineStationOrder
        self.lineEdgeOverrides = lineEdgeOverrides
        self.linePaths = linePaths
    }

    init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        let rawPoints = try container.decode([String: MetroSchematicPoint].self, forKey: .stationPoints)
        stationPoints = rawPoints.mapValues { CGPoint(x: $0.x, y: $0.y) }
        lineStationOrder = try container.decode([String: [String]].self, forKey: .lineStationOrder)
        lineEdgeOverrides = try container.decodeIfPresent(
            [String: [[String]]].self,
            forKey: .lineEdgeOverrides
        ) ?? [:]
        let rawLinePaths = try container.decodeIfPresent(
            [String: [[MetroSchematicPoint]]].self,
            forKey: .linePaths
        ) ?? [:]
        linePaths = rawLinePaths.mapValues { polylines in
            polylines.map { polyline in
                polyline.map { CGPoint(x: $0.x, y: $0.y) }
            }
        }
    }

    static func load() -> MetroSchematicReference {
        let bundle = Bundle(for: MetroSchematicReferenceBundleToken.self)
        let url = bundle.url(forResource: "metro_schematic_points", withExtension: "json") ??
            Bundle.main.url(forResource: "metro_schematic_points", withExtension: "json")

        guard let url else {
            return MetroSchematicReference()
        }

        do {
            let data = try Data(contentsOf: url)
            return try JSONDecoder().decode(MetroSchematicReference.self, from: data)
        } catch {
            return MetroSchematicReference()
        }
    }
}

private struct MetroSchematicPoint: Decodable {
    let x: Double
    let y: Double
}

private final class MetroSchematicReferenceBundleToken {}

private extension MetroLine {
    var isRingMetroLine: Bool {
        id == "5" ||
            id == "95" ||
            id == "97" ||
            nameRu.localizedCaseInsensitiveContains("кольц")
    }
}

private extension CGRect {
    var corners: [CGPoint] {
        [
            CGPoint(x: minX, y: minY),
            CGPoint(x: maxX, y: minY),
            CGPoint(x: minX, y: maxY),
            CGPoint(x: maxX, y: maxY)
        ]
    }
}
