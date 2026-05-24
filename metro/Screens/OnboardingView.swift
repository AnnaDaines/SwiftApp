import SwiftUI

struct OnboardingView: View {
    @EnvironmentObject private var store: MetroAppStore
    @State private var selected: AccessibilityClass = .limitedMobility

    var body: some View {
        ZStack {
            Color.metroBackground.ignoresSafeArea()

            VStack(spacing: 14) {
                VStack(spacing: 4) {
                    Text("Метро Москвы")
                        .font(.system(size: 34, weight: .semibold))
                        .minimumScaleFactor(0.82)
                        .frame(maxWidth: .infinity)

                    Text("Выберите режим")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }
                .multilineTextAlignment(.center)

                VStack(spacing: 0) {
                    ForEach(Array(AccessibilityClass.allCases.enumerated()), id: \.element.id) { index, userClass in
                        optionRow(for: userClass)

                        if index < AccessibilityClass.allCases.count - 1 {
                            Divider()
                                .padding(.leading, 52)
                        }
                    }
                }

                Spacer(minLength: 0)

                Button {
                    store.finishOnboarding(selected)
                } label: {
                    Label("Начать", systemImage: "arrow.right")
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 14)
                }
                .buttonStyle(.glassProminent)
                .controlSize(.regular)
                .accessibilityIdentifier(AccessibilityID.onboardingStart)

            }
            .padding(24)
            .frame(
                maxWidth: 520,
                maxHeight: .infinity,
                alignment: .top
            )
        }
    }

    @ViewBuilder
    private func optionRow(for userClass: AccessibilityClass) -> some View {
        let isSelected = selected == userClass

        Button {
            selected = userClass
        } label: {
            HStack(spacing: 12) {
                Image(systemName: icon(for: userClass))
                    .font(.headline)
                    .frame(width: 28, height: 28)
                    .foregroundStyle(.primary)
                    .opacity(isSelected ? 1 : 0.68)

                VStack(alignment: .leading, spacing: 4) {
                    Text(userClass.title)
                        .font(.headline)
                        .lineLimit(1)
                        .minimumScaleFactor(0.82)

                    Text(description(for: userClass))
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .lineLimit(1)
                }

                Spacer()

                Image(systemName: isSelected ? "checkmark.circle.fill" : "circle")
                    .font(.title3)
                    .symbolRenderingMode(.monochrome)
                    .foregroundStyle(.primary)
                    .opacity(isSelected ? 1 : 0.24)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, 14)
            .padding(.vertical, 12)
            .background(isSelected ? Color.primary.opacity(0.055) : Color.clear)
            .clipShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
            .contentShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
        }
        .buttonStyle(.plain)
        .accessibilityIdentifier(AccessibilityID.onboardingOption(userClass.rawValue))
    }

    private func icon(for userClass: AccessibilityClass) -> String {
        switch userClass {
        case .blindLowVision:
            return "eye"

        case .wheelchair:
            return "figure.roll"

        case .limitedMobility:
            return "figure.walk"

        case .noProblem:
            return "figure.walk.motion"
        }
    }

    private func description(for userClass: AccessibilityClass) -> String {
        switch userClass {
        case .blindLowVision:
            return "Тактильная навигация"

        case .wheelchair:
            return "Лифты и широкие проходы"

        case .limitedMobility:
            return "Меньше ступеней"

        case .noProblem:
            return "Обычный маршрут"
        }
    }
}
