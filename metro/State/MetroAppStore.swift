import Combine
import OSLog
import SwiftUI

@MainActor
final class MetroAppStore: ObservableObject {
    let repository = MetroRepository.shared
    private let routeEngine = RouteEngine()
    private var database: MetroDatabase?

    @Published var profile: UserProfile?
    @Published var favorites: [FavoriteRoute] = []
    @Published var fromStation: MetroStation?
    @Published var toStation: MetroStation?
    @Published var selectedStation: MetroStation?
    @Published var selectedTab: MetroTab = .map
    @Published var endpointPickMode: RouteEndpoint?
    @Published var route: MetroRouteResult?
    @Published var query = ""
    @Published var storageError: String?

    init() {
        if ProcessInfo.processInfo.arguments.contains(AppLaunchArgument.resetState) {
            do {
                try MetroDatabase.resetPersistentStore()
                AppLog.storage.info("Persistent store reset for UI testing")
            } catch {
                AppLog.storage.error("Persistent store reset failed: \(error.localizedDescription, privacy: .public)")
            }
        }

        do {
            let db = try MetroDatabase()
            database = db
            profile = try db.loadProfile()
            favorites = try db.loadFavorites()
            AppLog.storage.info("Store loaded: profile=\(self.profile != nil), favorites=\(self.favorites.count)")
        } catch {
            database = nil
            storageError = error.localizedDescription
            AppLog.storage.error("Store initialization failed: \(error.localizedDescription, privacy: .public)")
        }
    }

    var activeProfile: UserProfile {
        profile ?? UserProfile(userClass: .limitedMobility, completedOnboarding: false)
    }

    var searchResults: [StationSearchItem] {
        repository.searchCoreStationItems(query)
    }

    func finishOnboarding(_ userClass: AccessibilityClass) {
        AppLog.ui.info("Onboarding finished with class=\(userClass.rawValue, privacy: .public)")
        saveProfile(UserProfile(userClass: userClass))
    }

    func saveProfile(_ nextProfile: UserProfile) {
        profile = nextProfile
        do {
            try database?.saveProfile(nextProfile)
        } catch {
            storageError = error.localizedDescription
        }
        rebuildRoute()
    }

    func setFrom(_ station: MetroStation) {
        guard isCoreMetroStation(station) else { return }
        fromStation = station
        AppLog.routing.info("Route origin selected: \(station.id, privacy: .public) \(station.nameRu, privacy: .public)")
        endpointPickMode = nil
        rebuildRoute()
    }

    func setTo(_ station: MetroStation) {
        guard isCoreMetroStation(station) else { return }
        toStation = station
        AppLog.routing.info("Route destination selected: \(station.id, privacy: .public) \(station.nameRu, privacy: .public)")
        endpointPickMode = nil
        rebuildRoute()
    }

    func startEndpointPick(_ endpoint: RouteEndpoint) {
        AppLog.ui.info("Endpoint pick started: \(String(describing: endpoint), privacy: .public)")
        endpointPickMode = endpoint
        query = ""
    }

    func selectEndpointStation(_ station: MetroStation) {
        switch endpointPickMode {
        case .from:
            setFrom(station)
        case .to:
            setTo(station)
        case nil:
            selectedStation = station
            return
        }
        selectedTab = .map
    }

    func swapStations() {
        let oldFrom = fromStation
        fromStation = toStation
        toStation = oldFrom
        AppLog.routing.info("Route endpoints swapped")
        rebuildRoute()
    }

    func rebuildRoute() {
        guard let fromStation, let toStation else {
            route = nil
            return
        }
        let signpost = AppLog.performance.beginInterval("route.rebuild")
        let start = ContinuousClock.now
        route = routeEngine.buildRoute(from: fromStation.id, to: toStation.id, profile: activeProfile)
        let elapsed = start.duration(to: .now)
        AppLog.performance.endInterval("route.rebuild", signpost)
        if let route {
            AppLog.routing.info(
                "Route rebuilt reachable=\(route.reachable) from=\(fromStation.id, privacy: .public) to=\(toStation.id, privacy: .public) stations=\(route.stationsCount) transfers=\(route.transfersCount) elapsed=\(String(describing: elapsed), privacy: .public)"
            )
        }
    }

    func saveCurrentRoute() {
        guard let fromStation, let toStation else { return }
        let favorite = FavoriteRoute(
            fromStationId: fromStation.id,
            toStationId: toStation.id,
            title: "\(fromStation.nameRu) -> \(toStation.nameRu)"
        )
        do {
            try database?.saveFavorite(favorite)
            favorites = try database?.loadFavorites() ?? favorites
            AppLog.storage.info("Favorite saved: \(favorite.fromStationId, privacy: .public)->\(favorite.toStationId, privacy: .public)")
        } catch {
            storageError = error.localizedDescription
            AppLog.storage.error("Favorite save failed: \(error.localizedDescription, privacy: .public)")
        }
    }

    func openFavorite(_ favorite: FavoriteRoute) {
        fromStation = repository.station(id: favorite.fromStationId).flatMap { isCoreMetroStation($0) ? $0 : nil }
        toStation = repository.station(id: favorite.toStationId).flatMap { isCoreMetroStation($0) ? $0 : nil }
        rebuildRoute()
    }

    func deleteFavorite(_ favorite: FavoriteRoute) {
        do {
            try database?.deleteFavorite(id: favorite.id)
            favorites = try database?.loadFavorites() ?? []
        } catch {
            storageError = error.localizedDescription
        }
    }

    func isCoreMetroStation(_ station: MetroStation) -> Bool {
        repository.isCoreMetroStation(station)
    }
}
