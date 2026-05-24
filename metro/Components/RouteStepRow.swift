import SwiftUI

struct RouteStepRow: View {
    let step: RouteStep
    let index: Int
    let isLast: Bool

    var body: some View {
        HStack(alignment: .top, spacing: 10) {
            VStack(spacing: 4) {
                Image(systemName: icon(for: step.kind))
                    .symbolRenderingMode(.monochrome)
                    .font(.system(size: 13, weight: .bold))
                    .foregroundStyle(iconColor)
                    .frame(width: 26, height: 26)
                    .background(iconColor.opacity(0.13), in: Circle())
                if !isLast {
                    Rectangle()
                        .fill(Color.primary.opacity(0.12))
                        .frame(width: 1, height: 48)
                }
            }

            VStack(alignment: .leading, spacing: 2) {
                Text(step.title)
                    .font(.subheadline.weight(.semibold))
                    .lineLimit(1)
                    .minimumScaleFactor(0.78)
                Text(step.subtitle)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .lineLimit(2)
            }
            Spacer(minLength: 0)
        }
        .padding(.horizontal, 10)
        .padding(.vertical, 8)
        .background(Color.metroSurface.opacity(0.55))
        .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
    }

    private var iconColor: Color {
        switch step.kind {
        case .start: .metroRoute
        case .ride: .metroAccent
        case .transfer: .orange
        case .arrive: .metroDestination
        }
    }

    private func icon(for kind: RouteStepKind) -> String {
        switch kind {
        case .start: "play.fill"
        case .ride: "tram.fill"
        case .transfer: "arrow.triangle.branch"
        case .arrive: "checkmark"
        }
    }
}
