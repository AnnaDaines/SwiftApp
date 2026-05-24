import OSLog

enum AppLog {
    static let subsystem = "afalin.metro"

    static let app = Logger(subsystem: subsystem, category: "app")
    static let routing = Logger(subsystem: subsystem, category: "routing")
    static let storage = Logger(subsystem: subsystem, category: "storage")
    static let seed = Logger(subsystem: subsystem, category: "seed")
    static let ui = Logger(subsystem: subsystem, category: "ui")

    static let performance = OSSignposter(subsystem: subsystem, category: "performance")
}

enum AppLaunchArgument {
    static let resetState = "-metro-reset-state"
}
