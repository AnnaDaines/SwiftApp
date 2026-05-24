enum AccessibilityID {
    static let map = "map.canvas"
    static let routeFrom = "route.from"
    static let routeTo = "route.to"
    static let routeSwap = "route.swap"
    static let routeSummary = "route.summary"
    static let routeSummaryShow = "route.summary.show"
    static let routeSave = "route.save"
    static let onboardingStart = "onboarding.start"
    static let searchList = "search.list"

    static func onboardingOption(_ rawValue: String) -> String {
        "onboarding.option.\(rawValue)"
    }

    static func stationRow(_ stationId: String) -> String {
        "station.row.\(stationId)"
    }

    static func stationSetFrom(_ stationId: String) -> String {
        "station.setFrom.\(stationId)"
    }

    static func stationSetTo(_ stationId: String) -> String {
        "station.setTo.\(stationId)"
    }
}
