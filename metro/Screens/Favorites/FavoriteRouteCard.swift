import SwiftUI

struct FavoriteRouteCard: View {
    @EnvironmentObject private var store: MetroAppStore
    let favorite: FavoriteRoute
    let onOpen: () -> Void

    var body: some View {
        HStack(spacing: 12) {
            routeDots

            VStack(alignment: .leading, spacing: 8) {
                Text(routeTitle)
                    .font(.headline)
                    .foregroundStyle(.primary)
                    .lineLimit(2)
                    .multilineTextAlignment(.leading)
                Label(favorite.createdAt.formatted(date: .abbreviated, time: .shortened), systemImage: "clock")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }

            Spacer()

            Image(systemName: "chevron.right")
                .font(.caption.weight(.bold))
                .foregroundStyle(.tertiary)
        }
        .contentShape(Rectangle())
        .onTapGesture(perform: onOpen)
        .padding(14)
        .background(Color.metroPanel.opacity(0.64))
        .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
    }

    private var routeDots: some View {
        VStack(spacing: 5) {
            Circle()
                .fill(Color.metroRoute)
                .frame(width: 12, height: 12)
            Rectangle()
                .fill(Color.primary.opacity(0.16))
                .frame(width: 1, height: 24)
            Circle()
                .fill(Color.metroDestination)
                .frame(width: 12, height: 12)
        }
    }

    private var routeTitle: String {
        let from = store.repository.station(id: favorite.fromStationId)?.nameRu
        let to = store.repository.station(id: favorite.toStationId)?.nameRu
        if let from, let to {
            return "\(from) -> \(to)"
        }
        return favorite.title
    }
}
