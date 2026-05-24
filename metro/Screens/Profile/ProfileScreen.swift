import SwiftUI

struct ProfileScreen: View {
    @EnvironmentObject private var store: MetroAppStore

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 22) {
                    currentProfileCard
                    accessibilityModesSection
                    routeImpactSection
                    storageErrorMessage
                }
                .padding(.horizontal, 24)
                .padding(.vertical, 28)
                .frame(maxWidth: 760, alignment: .leading)
                .frame(maxWidth: .infinity)
            }
            .background(Color.metroBackground.ignoresSafeArea())
            .navigationTitle("Профиль")
            .navigationBarTitleDisplayMode(.inline)
        }
    }

    private var headerSection: some View {
        VStack(alignment: .leading) {
            Text("Ваш способ передвижения")
                .font(.system(size: 34, weight: .bold))
                .foregroundStyle(.primary)

            Text("Маршрут подстраивается под ваши потребности")
                .font(.title3)
                .foregroundStyle(.tertiary)
                .fixedSize(horizontal: false, vertical: true)
        }
    }

    private var currentProfileCard: some View {
        let userClass = store.activeProfile.userClass

        return HStack(spacing: 14) {
            Image(systemName: icon(for: userClass))
                .font(.system(size: 22, weight: .semibold))
                .frame(width: 44, height: 44)
                .foregroundStyle(.primary)
                .background(Color.primary.opacity(0.06), in: Circle())

            VStack(alignment: .leading, spacing: 6) {
                Text(publicTitle(for: userClass))
                    .font(.headline)

                Text(publicDescription(for: userClass))
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .lineLimit(2)
            }

            Spacer()
        }
        .padding(16)
        .metroGlassPanel(cornerRadius: 18)
    }

    private var accessibilityModesSection: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Режим маршрута")
                .font(.headline)

            VStack(spacing: 0) {
                ForEach(AccessibilityClass.allCases) { userClass in
                    accessibilityModeCard(for: userClass)

                    if userClass != AccessibilityClass.allCases.last {
                        Divider()
                            .padding(.leading, 52)
                    }
                }
            }
            .padding(.vertical, 6)
            .metroGlassPanel(cornerRadius: 18)
        }
    }

    private func accessibilityModeCard(for userClass: AccessibilityClass) -> some View {
        let isSelected = store.activeProfile.userClass == userClass

        return Button {
            store.saveProfile(UserProfile(userClass: userClass))
        } label: {
            HStack(spacing: 12) {
                Image(systemName: icon(for: userClass))
                    .font(.system(size: 18, weight: .semibold))
                    .frame(width: 32, height: 32)
                    .foregroundStyle(.primary)
                    .background(Color.primary.opacity(0.055), in: Circle())

                VStack(alignment: .leading, spacing: 5) {
                    Text(publicTitle(for: userClass))
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(.primary)

                    Text(publicDescription(for: userClass))
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .lineLimit(1)
                        .minimumScaleFactor(0.82)
                }

                Spacer()

                if isSelected {
                    Image(systemName: "checkmark")
                        .font(.system(size: 15, weight: .bold))
                        .foregroundStyle(Color.metroAccent)
                }
            }
            .padding(.horizontal, 14)
            .padding(.vertical, 11)
            .background(isSelected ? Color.primary.opacity(0.045) : Color.clear)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }

    private var routeImpactSection: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Учитывается в маршруте")
                .font(.headline)

            LazyVGrid(
                columns: [
                    GridItem(.adaptive(minimum: 132), spacing: 8)
                ],
                alignment: .leading,
                spacing: 8
            ) {
                ForEach(routeImpactItems(for: store.activeProfile.userClass), id: \.title) { item in
                    impactChip(icon: item.icon, title: item.title)
                }
            }
        }
    }

    private func impactChip(icon: String, title: String) -> some View {
        HStack(spacing: 8) {
            Image(systemName: icon)
                .font(.system(size: 14, weight: .semibold))
                .foregroundStyle(.secondary)

            Text(title)
                .font(.caption.weight(.semibold))
                .lineLimit(1)
                .minimumScaleFactor(0.82)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, 12)
        .padding(.vertical, 10)
        .metroGlassPanel(cornerRadius: 16)
    }

    private func routeImpactItems(for userClass: AccessibilityClass) -> [(icon: String, title: String)] {
        switch userClass {
        case .blindLowVision:
            return [
                ("hand.point.up.braille", "Тактильность"),
                ("person.badge.shield.checkmark", "Помощь"),
                ("rectangle.and.hand.point.up.left", "Платформа")
            ]

        case .wheelchair:
            return [
                ("figure.roll", "Лифты"),
                ("rectangle.portrait.and.arrow.right", "Проходы"),
                ("figure.stairs", "Лестницы")
            ]

        case .limitedMobility:
            return [
                ("figure.stairs", "Ступени"),
                ("arrow.up.right", "Эскалаторы"),
                ("arrow.triangle.branch", "Пересадки")
            ]

        case .noProblem:
            return [
                ("point.topleft.down.curvedto.point.bottomright.up", "Обычный"),
                ("arrow.triangle.branch", "Пересадки"),
                ("clock", "Без штрафов")
            ]
        }
    }

    @ViewBuilder
    private var storageErrorMessage: some View {
        if let storageError = store.storageError {
            Text(storageError)
                .font(.footnote)
                .foregroundStyle(Color.metroDanger)
                .padding(14)
                .background(Color.metroDanger.opacity(0.10))
                .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
        }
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

    private func publicTitle(for userClass: AccessibilityClass) -> String {
        switch userClass {
        case .blindLowVision:
            return "Плохо вижу"

        case .wheelchair:
            return "На коляске"

        case .limitedMobility:
            return "Тяжело идти"

        case .noProblem:
            return "Без ограничений"
        }
    }

    private func publicDescription(for userClass: AccessibilityClass) -> String {
        switch userClass {
        case .blindLowVision:
            return "Тактильность и помощь"

        case .wheelchair:
            return "Лифты и широкие проходы"

        case .limitedMobility:
            return "Меньше ступеней и тяжёлых переходов"

        case .noProblem:
            return "Без дополнительных штрафов"
        }
    }
}
