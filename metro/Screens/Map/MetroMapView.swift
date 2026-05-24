import SwiftUI

struct MetroMapView: View {
    let lines: [MetroLine]
    let stations: [MetroStation]
    let routeStationIds: [String]
    let fromId: String?
    let toId: String?
    let onStationTap: (MetroStation) -> Void

    let renderModel: MetroMapRenderModel

    @State var camera = MetroMapCamera()

    init(
        lines: [MetroLine],
        stations: [MetroStation],
        connections: [MetroConnection],
        renderModel: MetroMapRenderModel? = nil,
        routeStationIds: [String],
        fromId: String?,
        toId: String?,
        onStationTap: @escaping (MetroStation) -> Void
    ) {
        self.lines = lines
        self.stations = stations
        self.renderModel = renderModel ?? MetroMapRenderModelBuilder().build(
            lines: lines,
            stations: stations,
            connections: connections
        )
        self.routeStationIds = routeStationIds
        self.fromId = fromId
        self.toId = toId
        self.onStationTap = onStationTap
    }

    var body: some View {
        GeometryReader { proxy in
            Canvas(opaque: true, rendersAsynchronously: true) { context, size in
                draw(in: &context, size: size)
            }
            .background(Color.metroBackground)
            .contentShape(Rectangle())
            .gesture(dragGesture(in: proxy.size))
            .simultaneousGesture(zoomGesture(in: proxy.size))
            .simultaneousGesture(tapGesture)
            .onAppear {
                camera.fitIfNeeded(
                    bounds: renderModel.coreBounds,
                    viewport: proxy.size
                )
            }
            .onChange(of: proxy.size) { _, nextSize in
                camera.refitIfViewportChanged(
                    bounds: renderModel.coreBounds,
                    viewport: nextSize
                )
            }
        }
        .background(Color.metroBackground)
        .accessibilityIdentifier(AccessibilityID.map)
    }
}
