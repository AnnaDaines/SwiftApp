import SwiftUI

struct RouteSelectorPanel: View {
    @EnvironmentObject private var store: MetroAppStore
    var onRouteDetails: () -> Void = {}

    var body: some View {
        VStack(spacing: 10) {
            endpointPicker

            if let route = store.route {
                routeMenu(route)
            }
        }
    }

    private var endpointPicker: some View {
        HStack(alignment: .center, spacing: 8) {
            stationChip(title: "Откуда", icon: "location.fill", station: store.fromStation, tint: .metroRoute) {
                store.startEndpointPick(.from)
            }
            .accessibilityIdentifier(AccessibilityID.routeFrom)

            swapButton

            stationChip(title: "Куда", icon: "mappin.and.ellipse", station: store.toStation, tint: .metroDestination) {
                store.startEndpointPick(.to)
            }
            .accessibilityIdentifier(AccessibilityID.routeTo)
        }
    }

    private var swapButton: some View {
        Button {
            store.swapStations()
        } label: {
            Image(systemName: "arrow.up.arrow.down")
                .symbolRenderingMode(.monochrome)
                .font(.system(size: 14, weight: .bold))
                .frame(width: 38, height: 38)
        }
        .buttonStyle(.glass)
        .buttonBorderShape(.circle)
        .foregroundStyle(Color.primary.opacity(0.78))
        .help("Поменять местами")
        .accessibilityIdentifier(AccessibilityID.routeSwap)
    }

    private func stationChip(title: String, icon: String, station: MetroStation?, tint: Color, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            HStack(spacing: 10) {
                Image(systemName: icon)
                    .symbolRenderingMode(.monochrome)
                    .font(.system(size: 13, weight: .bold))
                    .foregroundStyle(tint)
                    .frame(width: 26, height: 26)
                    .background(tint.opacity(0.14), in: Circle())

                VStack(alignment: .leading, spacing: 2) {
                    Text(title)
                        .font(.caption2.weight(.medium))
                        .foregroundStyle(.secondary)
                    Text(station?.nameRu ?? "Выберите станцию")
                        .font(.subheadline.weight(.semibold))
                        .lineLimit(1)
                        .minimumScaleFactor(0.64)
                }
                Spacer(minLength: 0)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, 10)
            .padding(.vertical, 8)
            .contentShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
        }
        .buttonStyle(.glass)
        .buttonBorderShape(.roundedRectangle(radius: 18))
        .help("Выбрать \(title.lowercased())")
    }

    private func routeMenu(_ route: MetroRouteResult) -> some View {
        Button(action: onRouteDetails) {
            HStack(spacing: 10) {
                Image(systemName: "list.bullet.rectangle")
                    .font(.system(size: 15, weight: .semibold))
                    .frame(width: 30, height: 30)
                    .foregroundStyle(Color.metroAccent)
                    .background(Color.metroAccent.opacity(0.12), in: Circle())

                VStack(alignment: .leading, spacing: 2) {
                    Text("Маршрут")
                        .font(.subheadline.weight(.semibold))
                    Text("\(route.stationsCount) \(stationWord(for: route.stationsCount))")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .lineLimit(1)
                }

                Spacer(minLength: 0)

                Image(systemName: "chevron.up")
                    .font(.caption.weight(.bold))
                    .foregroundStyle(.secondary)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, 6)
            .padding(.vertical, 5)
            //.contentShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
        }
        .buttonStyle(.glassProminent)
        .accessibilityIdentifier(AccessibilityID.routeSummaryShow)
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

    private func transferWord(for count: Int) -> String {
        let lastTwo = count % 100
        if (11...14).contains(lastTwo) {
            return "пересадок"
        }
        switch count % 10 {
        case 1:
            return "пересадка"
        case 2...4:
            return "пересадки"
        default:
            return "пересадок"
        }
    }
}
