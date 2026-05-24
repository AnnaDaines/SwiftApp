enum MetroTab: Hashable {
    case map
    case favorites
    case profile
}

enum RouteEndpoint {
    case from
    case to

    var title: String {
        switch self {
        case .from: "станцию отправления"
        case .to: "станцию назначения"
        }
    }
}
