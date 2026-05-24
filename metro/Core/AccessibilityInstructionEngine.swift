import Foundation

public enum AccessibilityInstructionEngine {
    public static func stationInstruction(for station: MetroStation, profile: UserProfile) -> [String] {
        let accessibility = station.accessibility
        switch profile.userClass {
        case .blindLowVision:
            return [
                accessibility.hasTactileNavigation
                    ? "Идите по тактильной линии до вестибюля"
                    : "Тактильная навигация ограничена: держитесь правой стороны и просите дежурного о сопровождении",
                accessibility.hasStaffHelp
                    ? "На станции отмечена помощь персонала"
                    : "Помощь персонала не гарантирована, закладывайте запас внимания на пересадку",
                accessibility.platformGap > 2
                    ? "У платформы заметный зазор: входите в поезд ближе к центральным дверям"
                    : "Зазор платформы низкий"
            ]
        case .wheelchair:
            return [
                accessibility.hasElevator
                    ? "Используйте лифт, он основной рекомендуемый путь"
                    : "Лифта нет: станция получает высокий штраф в маршруте",
                accessibility.hasWideGate
                    ? "Проходите через широкий турникет"
                    : "Широкий турникет не отмечен, может потребоваться помощь сотрудника",
                accessibility.hasStairs
                    ? "Есть лестницы: избегайте этой станции как точки пересадки, если есть альтернатива"
                    : "Лестничный участок не требуется"
            ]
        case .limitedMobility:
            return [
                accessibility.hasEscalator
                    ? "Идите к эскалатору, это самый лёгкий сценарий"
                    : "Эскалатор не отмечен, маршрут получает штраф за подъём",
                accessibility.hasElevator
                    ? "Лифт доступен как запасной вариант"
                    : "Лифта нет, учитывается повышенная сложность",
                accessibility.stairsScore >= 6
                    ? "Много ступеней: лучше выбрать пересадку или соседнюю станцию"
                    : "Ступеней немного"
            ]
        case .noProblem:
            return [
                accessibility.hasEscalator
                    ? "На станции есть эскалатор"
                    : "Эскалатор не отмечен",
                accessibility.hasElevator
                    ? "Лифт доступен как альтернативный путь"
                    : "Лифт не отмечен",
                accessibility.stairsScore >= 6
                    ? "Есть заметный лестничный участок"
                    : "Лестничная нагрузка низкая"
            ]
        }
    }

    public static func stationCost(_ station: MetroStation, profile: UserProfile) -> Double {
        let data = station.accessibility
        let weights = profile.weights
        var cost = 0.0
        if data.hasStairs {
            cost += weights.stairs * data.stairsScore
        }
        if data.hasEscalator {
            cost += weights.escalator
        }
        if data.hasElevator {
            cost += weights.elevator
        }
        if data.hasTactileNavigation {
            cost += weights.tactileNavigation
        }
        if data.hasWideGate {
            cost += weights.wideGate
        }
        if data.hasStaffHelp {
            cost += weights.staffHelp
        }
        cost += weights.transferComplexity * data.transferComplexity
        cost += weights.platformGap * data.platformGap
        return max(0.1, cost)
    }

    public static func featureRows(for station: MetroStation) -> [(String, Bool)] {
        [
            ("Лифт", station.accessibility.hasElevator),
            ("Эскалатор", station.accessibility.hasEscalator),
            ("Лестницы", station.accessibility.hasStairs),
            ("Тактильная навигация", station.accessibility.hasTactileNavigation),
            ("Широкий турникет", station.accessibility.hasWideGate),
            ("Помощь персонала", station.accessibility.hasStaffHelp)
        ]
    }
}
