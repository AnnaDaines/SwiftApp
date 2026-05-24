import OSLog
import SwiftUI

@main
struct SwiftMetroApp: App {
    @StateObject private var store = MetroAppStore()

    init() {
        MetroRepository.shared.preloadSearch()
        AppLog.app.info("Metro app launched")
    }

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(store)
        }
    }
}
