import SwiftUI

struct MapScreen: View {
    @EnvironmentObject private var store: MetroAppStore
    @State private var routeDetailsPresented = false
    @State private var routeDetailsDetent: PresentationDetent = .height(168)

    private static let mapData = MetroMapData(repository: .shared)

    var body: some View {
        NavigationStack {
            ZStack {
                MetroMapView(
                    lines: Self.mapData.lines,
                    stations: Self.mapData.stations,
                    connections: Self.mapData.connections,
                    renderModel: Self.mapData.renderModel,
                    routeStationIds: store.route?.stationIds ?? [],
                    fromId: store.fromStation?.id,
                    toId: store.toStation?.id
                ) { station in
                    store.selectedStation = station
                }

                VStack {
                    Spacer()

                    RouteSelectorPanel {
                        routeDetailsDetent = .height(168)
                        routeDetailsPresented = true
                    }
                    .frame(maxWidth: 760)
                    .padding(.horizontal, 16)
                    .padding(.bottom, 14)
                }
            }
            .sheet(item: $store.selectedStation) { station in
                StationDetailsView(station: station)
                    .environmentObject(store)
                    .presentationDetents([.medium, .large])
            }
            .sheet(isPresented: endpointSearchPresented) {
                SearchScreen()
                    .environmentObject(store)
                    .presentationDetents([.medium, .large])
            }
            .sheet(isPresented: routeDetailsBinding) {
                if let route = store.route {
                    RouteSummaryPanel(route: route)
                        .environmentObject(store)
                        .padding(.horizontal, 16)
                        .padding(.top, 10)
                        .presentationDetents(
                            [.height(168), .medium, .large],
                            selection: $routeDetailsDetent
                        )
                        .presentationDragIndicator(.visible)
                        .presentationBackgroundInteraction(.enabled(upThrough: .height(168)))
                }
            }
            .background(Color.metroBackground.ignoresSafeArea())
            .navigationTitle("Метро")
            .navigationBarTitleDisplayMode(.inline)
        }
    }

    private var endpointSearchPresented: Binding<Bool> {
        Binding {
            store.endpointPickMode != nil
        } set: { isPresented in
            if !isPresented {
                store.endpointPickMode = nil
            }
        }
    }

    private var routeDetailsBinding: Binding<Bool> {
        Binding {
            routeDetailsPresented && store.route != nil
        } set: { isPresented in
            routeDetailsPresented = isPresented
        }
    }
}

private struct MetroMapData {
    let lines: [MetroLine]
    let stations: [MetroStation]
    let connections: [MetroConnection]
    let renderModel: MetroMapRenderModel

    init(repository: MetroRepository) {
        lines = repository.lines.filter(\.isCoreMetro)
        let visibleLineIds = Set(lines.map(\.id))
        stations = repository.coreStations
        connections = repository.connections.filter { connection in
            connection.isTransfer || visibleLineIds.contains(connection.lineId)
        }
        renderModel = MetroMapRenderModelBuilder().build(
            lines: lines,
            stations: stations,
            connections: connections
        )
    }
}
