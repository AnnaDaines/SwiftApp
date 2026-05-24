import SwiftUI

struct MetroMapStatusPill: View {
    @EnvironmentObject private var store: MetroAppStore

    var body: some View {
        HStack(spacing: 10) {
            Image(systemName: icon)
                .symbolRenderingMode(.monochrome)
                .font(.system(size: 15, weight: .semibold))
                .foregroundStyle(Color.metroAccent)
                .frame(width: 28, height: 28)
                .background(Color.metroAccent.opacity(0.10), in: Circle())

            VStack(alignment: .leading, spacing: 1) {
                Text(title)
                    .font(.subheadline.weight(.semibold))
                Text(subtitle)
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
        }
        .padding(.leading, 8)
        .padding(.trailing, 12)
        .padding(.vertical, 7)
        .metroGlassCapsule()
        .help("Текущий профиль и состояние маршрута")
    }

    private var icon: String {
        switch store.activeProfile.userClass {
        case .blindLowVision: "eye"
        case .wheelchair: "figure.roll"
        case .limitedMobility: "figure.walk"
        case .noProblem: "no problemo"
        }
    }

    private var title: String {
        store.route == nil ? "Доступный маршрут" : "Маршрут построен"
    }

    private var subtitle: String {
        if let route = store.route {
            return "\(route.transfersCount) пересадок · \(route.stationsCount) станций"
        }
        return store.activeProfile.userClass.shortTitle
    }
}
