import SwiftUI

struct RouteSummaryPanel: View {
    @EnvironmentObject private var store: MetroAppStore
    let route: MetroRouteResult

    var body: some View {
        NavigationStack {
            VStack(spacing: 12) {
                HStack(alignment: .center, spacing: 12) {
                    VStack(alignment: .leading, spacing: 5) {
                            routeMetric(icon: "figure.walk", text: "Сложность: \(String(format: "%.1f", route.totalCost))")
                            routeMetric(icon: "arrow.triangle.branch", text: "Число пересадок:\(route.transfersCount)")
                            routeMetric(icon: "circle.grid.cross", text: "Кол-во станций: \(route.stationsCount)")
                    }
                    .foregroundStyle(.secondary)
                    Spacer()
                    
                   
                    Button {
                        store.saveCurrentRoute()
                    } label: {
                        Label("", systemImage: "star.fill")
                            .labelStyle(.iconOnly)
                            .frame(width: 42, height: 36)
                        }
                        .buttonStyle(.glassProminent)
                        .tint(.metroAccent)
                        .accessibilityIdentifier(AccessibilityID.routeSave)
                    
                }
                
                ScrollView {
                    VStack(spacing: 8) {
                        let visibleSteps = Array(route.steps.prefix(6))
                        ForEach(Array(visibleSteps.enumerated()), id: \.element.id) { index, step in
                            RouteStepRow(step: step, index: index, isLast: index == visibleSteps.count - 1)
                        }
                        if route.steps.count > visibleSteps.count {
                            Text("Еще \(route.steps.count - visibleSteps.count) \(stepWord(for: route.steps.count - visibleSteps.count))")
                                .font(.caption.weight(.medium))
                                .foregroundStyle(.secondary)
                                .frame(maxWidth: .infinity, alignment: .center)
                                .padding(.vertical, 4)
                        }
                    }
                }
                .scrollIndicators(.hidden)
                .frame(maxHeight: .infinity)
            }
            .padding(14)
            .navigationTitle("Маршрут")
            .navigationBarTitleDisplayMode(.inline)
            .accessibilityIdentifier(AccessibilityID.routeSummary)
        }
    }

    private func routeMetric(icon: String, text: String) -> some View {
        Label(text, systemImage: icon)
            .font(.caption.weight(.medium))
            .labelStyle(.titleAndIcon)
    }

    private func stepWord(for count: Int) -> String {
        let lastTwo = count % 100
        if (11...14).contains(lastTwo) {
            return "шагов"
        }
        switch count % 10 {
        case 1:
            return "шаг"
        case 2...4:
            return "шага"
        default:
            return "шагов"
        }
    }
}
