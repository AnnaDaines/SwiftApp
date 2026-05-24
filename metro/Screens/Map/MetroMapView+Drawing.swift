import SwiftUI

extension MetroMapView {
    func draw(in context: inout GraphicsContext, size: CGSize) {
        drawBackdrop(context: &context, size: size)
        drawSchematicBackground(context: &context)
        drawRoute(context: &context)
        drawStations(context: &context, size: size)
    }

    func drawSchematicBackground(context: inout GraphicsContext) {
        let image = context.resolve(Image("MoscowMetroMap"))
        let origin = camera.screenPoint(from: renderModel.backgroundBounds.origin)
        let rect = CGRect(
            x: origin.x,
            y: origin.y,
            width: renderModel.backgroundBounds.width * camera.scale,
            height: renderModel.backgroundBounds.height * camera.scale
        )

        context.draw(image, in: rect)
    }

    func drawRoute(context: inout GraphicsContext) {
        guard routeStationIds.count > 1 else { return }

        for index in 0..<(routeStationIds.count - 1) {
            let fromStationId = routeStationIds[index]
            let toStationId = routeStationIds[index + 1]

            guard
                let startPoint = renderModel.pointByStationId[fromStationId],
                let endPoint = renderModel.pointByStationId[toStationId]
            else {
                continue
            }

            let start = camera.screenPoint(from: startPoint)
            let end = camera.screenPoint(from: endPoint)

            guard distance(start, end) > 1 else { continue }

            let edge = routeEdge(from: fromStationId, to: toStationId)
            var path = Path()
            path.move(to: start)
            if let control = edge?.control {
                path.addQuadCurve(to: end, control: camera.screenPoint(from: control))
            } else {
                path.addLine(to: end)
            }

            context.stroke(
                path,
                with: .color(.black.opacity(0.34)),
                style: StrokeStyle(lineWidth: 13, lineCap: .round, lineJoin: .round)
            )

            context.stroke(
                path,
                with: .color(.metroRoute),
                style: StrokeStyle(lineWidth: 6.4, lineCap: .round, lineJoin: .round)
            )
        }
    }

    func routeEdge(from fromStationId: String, to toStationId: String) -> MetroMapEdge? {
        renderModel.graphEdges.first { edge in
            (edge.fromStationId == fromStationId && edge.toStationId == toStationId) ||
                (edge.fromStationId == toStationId && edge.toStationId == fromStationId)
        }
    }

    func drawStations(
        context: inout GraphicsContext,
        size: CGSize
    ) {
        let routeSet = Set(routeStationIds)
        let viewport = CGRect(
            x: -90,
            y: -90,
            width: size.width + 180,
            height: size.height + 180
        )

        for marker in renderModel.stationMarkers {
            guard isSelected(marker, routeSet: routeSet) else {
                continue
            }

            drawStation(
                marker,
                routeSet: routeSet,
                viewport: viewport,
                context: &context
            )
        }
    }

    func drawStation(
        _ marker: VisualStationMarker,
        routeSet: Set<String>,
        viewport: CGRect,
        context: inout GraphicsContext
    ) {
        let point = camera.screenPoint(from: marker.point)

        guard viewport.contains(point) else { return }

        let selected = isSelected(marker, routeSet: routeSet)
        let interchange = isInterchange(marker)

        let overview = camera.scale < 0.58
        let radius = selected ? 5.8 : interchange ? (overview ? 3.2 : 4.1) : (overview ? 1.7 : 2.2)
        let outer = circleRect(center: point, radius: radius)

        let innerRadius = selected ? max(1.7, radius - 1.8) : interchange ? max(1.5, radius - 1.7) : max(0.9, radius - 1.1)
        let inner = circleRect(center: point, radius: innerRadius)

        context.fill(
            Path(ellipseIn: outer),
            with: .color(markerOuterColor(marker))
        )

        context.fill(
            Path(ellipseIn: inner),
            with: .color(.white)
        )

        if interchange && !overview {
            let coreRadius = max(1.1, innerRadius - 1.9)
            let core = circleRect(center: point, radius: coreRadius)

            context.fill(
                Path(ellipseIn: core),
                with: .color(markerOuterColor(marker).opacity(0.9))
            )
        }

        if shouldDrawLabel(marker, selected: selected, interchange: interchange) {
            drawLabel(
                for: marker,
                at: point,
                radius: radius,
                selected: selected,
                context: &context
            )
        }
    }

    func drawLabel(
        for marker: VisualStationMarker,
        at point: CGPoint,
        radius: Double,
        selected: Bool,
        context: inout GraphicsContext
    ) {
        let labelPoint = CGPoint(
            x: point.x + radius + 4,
            y: point.y - 6
        )

        let labelWidth = min(
            180,
            max(42, Double(marker.title.count) * (selected ? 7.3 : 5.8) + 10)
        )

        let labelHeight = selected ? 18.0 : 15.0

        let background = CGRect(
            x: labelPoint.x - 3,
            y: labelPoint.y - labelHeight / 2,
            width: labelWidth,
            height: labelHeight
        )

        context.fill(
            Path(roundedRect: background, cornerRadius: 5),
            with: .color(Color.metroBackground.opacity(selected ? 0.92 : 0.74))
        )

        let text = Text(marker.title)
            .font(.system(
                size: selected ? 11 : 8.5,
                weight: selected ? .bold : .semibold
            ))
            .foregroundStyle(selected ? Color.primary : Color.primary.opacity(0.72))

        context.draw(text, at: labelPoint, anchor: .leading)
    }

    func isSelected(
        _ marker: VisualStationMarker,
        routeSet: Set<String>
    ) -> Bool {
        marker.stationId == fromId ||
            marker.stationId == toId ||
            routeSet.contains(marker.stationId)
    }

    func isInterchange(_ marker: VisualStationMarker) -> Bool {
        marker.lineIds.count > 1 || marker.representative.isInterchange
    }

    func shouldDrawLabel(
        _ marker: VisualStationMarker,
        selected: Bool,
        interchange: Bool
    ) -> Bool {
        selected ||
            marker.drawsLabel && (camera.scale > 0.68 || interchange && camera.scale > 0.42)
    }

    func markerOuterColor(_ marker: VisualStationMarker) -> Color {
        if marker.stationId == fromId {
            return .metroRoute
        }

        if marker.stationId == toId {
            return .metroDestination
        }

        let lineColor = lines.first {
            $0.id == marker.lineId
        }?.colorHex ?? "#111111"

        return Color(hex: lineColor)
    }

    func drawBackdrop(
        context: inout GraphicsContext,
        size: CGSize
    ) {
        let rect = CGRect(origin: .zero, size: size)

        context.fill(
            Path(rect),
            with: .linearGradient(
                Gradient(colors: [.metroBackground, .metroMapWash]),
                startPoint: .zero,
                endPoint: CGPoint(x: size.width, y: size.height)
            )
        )
    }

    func circleRect(center: CGPoint, radius: Double) -> CGRect {
        CGRect(
            x: center.x - radius,
            y: center.y - radius,
            width: radius * 2,
            height: radius * 2
        )
    }

    func distance(_ lhs: CGPoint, _ rhs: CGPoint) -> Double {
        hypot(lhs.x - rhs.x, lhs.y - rhs.y)
    }
}
