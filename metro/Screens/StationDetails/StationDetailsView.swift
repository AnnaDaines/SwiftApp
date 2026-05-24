import SwiftUI

struct StationDetailsView: View {
    @Environment(\.dismiss) private var dismiss
    @EnvironmentObject private var store: MetroAppStore
    let station: MetroStation

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                ScrollView {
                    VStack(alignment: .leading, spacing: 20) {
                        stationHeader
                        stationMetrics
                        instructionsBlock
                        nearbyBlock
                    }
                    .padding(20)
                    .padding(.bottom, 82)
                    .frame(maxWidth: 760, alignment: .leading)
                    .frame(maxWidth: .infinity)
                }

                stationActionBar
            }
            .navigationTitle("Станция")
            .navigationBarTitleDisplayMode(.inline)
        }
    }

    private var lineColor: Color {
        Color(hex: store.repository.line(id: station.lineId)?.colorHex ?? "#111111")
    }

    private var stationHeader: some View {
        HStack(alignment: .top, spacing: 14) {
            ZStack {
                Circle()
                    .fill(lineColor.opacity(0.16))
                    .frame(width: 54, height: 54)
                Image(systemName: station.isInterchange ? "arrow.triangle.branch" : "tram.fill")
                    .symbolRenderingMode(.monochrome)
                    .font(.system(size: 22, weight: .semibold))
                    .foregroundStyle(lineColor)
            }

            VStack(alignment: .leading, spacing: 8) {
                Text(station.nameRu)
                    .font(.system(size: 30, weight: .bold))
                    .lineLimit(2)
                    .minimumScaleFactor(0.75)
                Text(store.repository.line(id: station.lineId)?.nameRu ?? "")
                    .font(.headline)
                    .foregroundStyle(.secondary)
                HStack(spacing: 8) {
                    Label(station.isInterchange ? "Есть пересадки" : "", systemImage: station.isInterchange ? "arrow.triangle.branch" : "")
                }
                .font(.caption)
                .foregroundStyle(.secondary)
            }
            Spacer(minLength: 0)
        }
        .padding(16)
    }

    private var stationMetrics: some View {
        MetroInfoSection(title: "Параметры станции", icon:"") {
            LazyVGrid(columns: [GridItem(.adaptive(minimum: 150), spacing: 10)], spacing: 10) {
                ForEach(AccessibilityInstructionEngine.featureRows(for: station), id: \.0) { title, enabled in
                    stationMetric(title: title, enabled: enabled)
                }
            }
        }
    }

    private var instructionsBlock: some View {
        MetroInfoSection(title: "Инструкция для профиля", icon: "figure.walk.motion") {
            ForEach(Array(AccessibilityInstructionEngine.stationInstruction(for: station, profile: store.activeProfile).enumerated()), id: \.offset) { index, instruction in
                instructionRow(index: index, instruction: instruction)
            }
        }
    }

    private var nearbyBlock: some View {
        MetroInfoSection(title: "Соседние станции и пересадки", icon: "point.3.connected.trianglepath.dotted") {
            ForEach(store.repository.connections(from: station.id), id: \.toStationId) { connection in
                if let target = store.repository.station(id: connection.toStationId) {
                    nearbyRow(connection: connection, target: target)
                }
            }
        }
    }

    private var stationActionBar: some View {
        HStack(spacing: 10) {
            stationActionButton(title: "Отсюда", icon: "location.fill", tint: .metroAccent) {
                store.setFrom(station)
                closeSheet()
            }
            stationActionButton(title: "Сюда", icon: "mappin.and.ellipse", tint: .metroAccent) {
                store.setTo(station)
                closeSheet()
            }
        }
        .padding(14)
    }

    private func stationMetric(title: String, enabled: Bool) -> some View {
        HStack(spacing: 8) {
            Image(systemName: enabled ? "checkmark.circle.fill" : "minus.circle")
                .symbolRenderingMode(.monochrome)
                .foregroundStyle(enabled ? Color.metroDestination : Color.secondary)
            Text(title)
                .font(.subheadline)
                .lineLimit(2)
            Spacer(minLength: 0)
        }
        .padding(.horizontal, 11)
        .padding(.vertical, 10)
    }

    private func instructionRow(index: Int, instruction: String) -> some View {
        HStack(alignment: .top, spacing: 10) {
            Text("\(index + 1)")
                .font(.caption.bold())
                .foregroundStyle(.white)
                .frame(width: 22, height: 22)
                .background(lineColor)
                .clipShape(Circle())
            Text(instruction)
                .font(.subheadline)
                .fixedSize(horizontal: false, vertical: true)
            Spacer(minLength: 0)
        }
        .padding(12)
    }

    private func nearbyRow(connection: MetroConnection, target: MetroStation) -> some View {
        HStack(spacing: 10) {
            Image(systemName: connection.isTransfer ? "arrow.triangle.branch" : "tram.fill")
                .symbolRenderingMode(.monochrome)
                .frame(width: 22)
                .foregroundStyle(connection.isTransfer ? .orange : lineColor)
            VStack(alignment: .leading, spacing: 2) {
                Text(target.nameRu)
                    .font(.subheadline.weight(.semibold))
                Text(connection.isTransfer ? "Пересадка" : (store.repository.line(id: target.lineId)?.nameRu ?? "Линия"))
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
            Spacer()
        }
        .padding(10)
    }

    private func stationActionButton(title: String, icon: String, tint: Color, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Label(title, systemImage: icon)
                .font(.headline)
                .frame(maxWidth: .infinity)
                .padding(.vertical, 12)
        }
        .buttonStyle(.glassProminent)
        .tint(tint)
    }

    private func closeSheet() {
        store.selectedStation = nil
        store.selectedTab = .map
        dismiss()
    }
}
