import SwiftUI

struct MainMetroView: View {
    @EnvironmentObject private var store: MetroAppStore

    var body: some View {
        TabView(selection: $store.selectedTab) {
            MapScreen()
                .tabItem { Label("Карта", systemImage: "map") }
                .tag(MetroTab.map)
            FavoritesScreen()
                .tabItem { Label("Избранное", systemImage: "star") }
                .tag(MetroTab.favorites)
            ProfileScreen()
                .tabItem { Label("Профиль", systemImage: "person.crop.circle") }
                .tag(MetroTab.profile)
        }
        .tint(.metroAccent)
    }
}
