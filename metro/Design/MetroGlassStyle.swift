import SwiftUI

struct MetroGlassPanel: ViewModifier {
    let cornerRadius: CGFloat

    func body(content: Content) -> some View {
        content
            .background {
                RoundedRectangle(
                    cornerRadius: cornerRadius,
                    style: .continuous
                )
                .fill(.thinMaterial)
            }
            .overlay {
                RoundedRectangle(
                    cornerRadius: cornerRadius,
                    style: .continuous
                )
                .strokeBorder(
                    Color.primary.opacity(0.08),
                    lineWidth: 1
                )
            }
            .shadow(
                color: .black.opacity(0.06),
                radius: 10,
                x: 0,
                y: 4
            )
    }
}

struct MetroGlassCapsule: ViewModifier {
    func body(content: Content) -> some View {
        content
            .background {
                Capsule()
                    .fill(.thinMaterial)
            }
            .overlay {
                Capsule()
                    .strokeBorder(
                        Color.primary.opacity(0.08),
                        lineWidth: 1
                    )
            }
            .shadow(
                color: .black.opacity(0.05),
                radius: 8,
                x: 0,
                y: 3
            )
    }
}

extension View {
    func metroGlassPanel(cornerRadius: CGFloat = 16) -> some View {
        modifier(MetroGlassPanel(cornerRadius: cornerRadius))
    }

    func metroGlassCapsule() -> some View {
        modifier(MetroGlassCapsule())
    }
}
