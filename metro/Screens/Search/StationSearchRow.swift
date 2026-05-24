import SwiftUI

struct StationSearchRow: View {
    @EnvironmentObject private var store: MetroAppStore
    let item: StationSearchItem

    private var station: MetroStation { item.station }
    private var lineColor: Color { Color(hex: item.lineColorHex) }

    var body: some View {
        HStack(spacing: 4) {
            RoundedRectangle(cornerRadius: 3, style: .continuous)
                .fill(lineColor)
                .frame(width: 10, height: 44)

            VStack(alignment: .leading, spacing: 4) {
                Text(station.nameRu)
                    .font(.headline)
                    .lineLimit(1)
                    .minimumScaleFactor(0.7)
                Text(item.lineName)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .lineLimit(1)
            }

            Spacer(minLength: 6)

            HStack(spacing: 8) {
                endpointButton("От", icon: "location", tint: .metroRoute) {
                    store.setFrom(station)
                    store.selectedTab = .map
                }
                endpointButton("До", icon: "mappin.and.ellipse", tint: .metroAccent) {
                    store.setTo(station)
                    store.selectedTab = .map
                }
            }
        }
        .padding(12)
        .background(Color.metroPanel.opacity(0.64))
        .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
        .padding(.vertical, 2)
        .accessibilityElement(children: .contain)
        .accessibilityIdentifier(AccessibilityID.stationRow(station.id))
    }

    private func endpointButton(_ title: String, icon: String, tint: Color, action: @escaping () -> Void) -> some View {
        Button(action: action) {
                HStack(spacing: 6) {
                    Image(systemName: icon)
                        .font(.system(size: 14, weight: .semibold))

                    Text(title)
                        .font(.system(size: 14, weight: .semibold))
                }
                .frame(minWidth: 64, minHeight: 38)
                .padding(.horizontal, 10)
                .contentShape(Capsule())
            }
            .buttonStyle(.plain)
            .foregroundStyle(.white)
            .background(tint)
            .clipShape(Capsule())
        .accessibilityIdentifier(title == "От" ? AccessibilityID.stationSetFrom(station.id) : AccessibilityID.stationSetTo(station.id))
    }
}
