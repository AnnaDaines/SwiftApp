import Foundation

public enum AccessibilityClass: String, Codable, CaseIterable, Identifiable, Sendable {
    case blindLowVision
    case wheelchair
    case limitedMobility
    case noProblem

    public var id: String { rawValue }

    public var title: String {
        switch self {
        case .blindLowVision: "Слепой / слабовидящий"
        case .wheelchair: "Колясочник"
        case .limitedMobility: "Тяжело передвигаюсь"
        case .noProblem: "Нормально хожу"
        }
    }

    public var shortTitle: String {
        switch self {
        case .blindLowVision: "Зрение"
        case .wheelchair: "Коляска"
        case .limitedMobility: "Сложно идти"
        case .noProblem: "Без ограничений"
        }
    }
}

public struct AccessibilityWeights: Codable, Equatable, Sendable {
    public var stairs: Double
    public var escalator: Double
    public var elevator: Double
    public var tactileNavigation: Double
    public var wideGate: Double
    public var transferComplexity: Double
    public var platformGap: Double
    public var staffHelp: Double

    public static func defaults(for userClass: AccessibilityClass) -> AccessibilityWeights {
        switch userClass {
        case .blindLowVision:
            AccessibilityWeights(
                stairs: 1.0,
                escalator: 0.7,
                elevator: 0.2,
                tactileNavigation: -2.2,
                wideGate: -0.2,
                transferComplexity: 1.2,
                platformGap: 0.9,
                staffHelp: -1.4
            )
        case .wheelchair:
            AccessibilityWeights(
                stairs: 5.0,
                escalator: 1.8,
                elevator: -4.0,
                tactileNavigation: -0.2,
                wideGate: -2.4,
                transferComplexity: 1.8,
                platformGap: 2.2,
                staffHelp: -1.0
            )
        case .limitedMobility:
            AccessibilityWeights(
                stairs: 3.2,
                escalator: -1.0,
                elevator: -2.4,
                tactileNavigation: -0.2,
                wideGate: -0.8,
                transferComplexity: 1.4,
                platformGap: 1.5,
                staffHelp: -0.8
            )
        case .noProblem:
            AccessibilityWeights(
                stairs: 0,
                escalator: 0,
                elevator: 0,
                tactileNavigation: 0,
                wideGate: 0,
                transferComplexity: 0,
                platformGap: 0,
                staffHelp: 0,
            )
        }
    }
}

public struct UserProfile: Codable, Equatable, Sendable {
    public var userClass: AccessibilityClass
    public var weights: AccessibilityWeights
    public var completedOnboarding: Bool

    public init(userClass: AccessibilityClass, weights: AccessibilityWeights? = nil, completedOnboarding: Bool = true) {
        self.userClass = userClass
        self.weights = weights ?? AccessibilityWeights.defaults(for: userClass)
        self.completedOnboarding = completedOnboarding
    }
}

public struct FavoriteRoute: Identifiable, Codable, Equatable, Sendable {
    public let id: String
    public let fromStationId: String
    public let toStationId: String
    public let title: String
    public let createdAt: Date

    public init(id: String = UUID().uuidString, fromStationId: String, toStationId: String, title: String, createdAt: Date = Date()) {
        self.id = id
        self.fromStationId = fromStationId
        self.toStationId = toStationId
        self.title = title
        self.createdAt = createdAt
    }
}

public struct StationAccessibility: Codable, Equatable, Sendable {
    public var hasElevator: Bool
    public var hasEscalator: Bool
    public var hasStairs: Bool
    public var hasTactileNavigation: Bool
    public var hasWideGate: Bool
    public var hasStaffHelp: Bool
    public var stairsScore: Double
    public var transferComplexity: Double
    public var platformGap: Double

    public init(
        hasElevator: Bool,
        hasEscalator: Bool,
        hasStairs: Bool,
        hasTactileNavigation: Bool,
        hasWideGate: Bool,
        hasStaffHelp: Bool,
        stairsScore: Double,
        transferComplexity: Double,
        platformGap: Double
    ) {
        self.hasElevator = hasElevator
        self.hasEscalator = hasEscalator
        self.hasStairs = hasStairs
        self.hasTactileNavigation = hasTactileNavigation
        self.hasWideGate = hasWideGate
        self.hasStaffHelp = hasStaffHelp
        self.stairsScore = stairsScore
        self.transferComplexity = transferComplexity
        self.platformGap = platformGap
    }
}

public struct MetroLine: Identifiable, Equatable, Sendable {
    public let id: String
    public let nameRu: String
    public let nameEn: String
    public let colorHex: String
    public let order: Int
}

public extension MetroLine {
    var isCoreMetro: Bool {
        nameRu != "МЦК" && !nameRu.hasPrefix("МЦД")
    }
}

public struct MetroStation: Identifiable, Equatable, Sendable {
    public let id: String
    public let lineId: String
    public let nameRu: String
    public let nameEn: String
    public let x: Double
    public let y: Double
    public let order: Int
    public let isInterchange: Bool
    public let accessibility: StationAccessibility
}

public struct MetroConnection: Equatable, Sendable {
    public let fromStationId: String
    public let toStationId: String
    public let lineId: String
    public let baseCost: Double
    public let isTransfer: Bool
}

public enum RouteStepKind: String, Sendable {
    case start
    case ride
    case transfer
    case arrive
}

public struct RouteStep: Identifiable, Equatable, Sendable {
    public let id = UUID()
    public let kind: RouteStepKind
    public let title: String
    public let subtitle: String
    public let lineId: String?
    public let cost: Double
}

public struct MetroRouteResult: Equatable, Sendable {
    public let reachable: Bool
    public let message: String
    public let totalCost: Double
    public let transfersCount: Int
    public let stationsCount: Int
    public let stationIds: [String]
    public let steps: [RouteStep]

    public static func empty(_ message: String) -> MetroRouteResult {
        MetroRouteResult(
            reachable: false,
            message: message,
            totalCost: 0,
            transfersCount: 0,
            stationsCount: 0,
            stationIds: [],
            steps: []
        )
    }
}
