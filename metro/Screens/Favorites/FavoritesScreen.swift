import SwiftUI

struct FavoritesScreen: View {
    @EnvironmentObject private var store: MetroAppStore
    @State private var routeDetailsPresented = false

    var body: some View {
        NavigationStack {
            Group {
                if store.favorites.isEmpty {
                    ScrollView {
                        ContentUnavailableView("Нет избранных маршрутов", systemImage: "star", description: Text("Сохраните маршрут с карты"))
                            .frame(maxWidth: .infinity, minHeight: 360)
                    }
                } else {
                    List {
                        ForEach(store.favorites) { favorite in
                            FavoriteRouteCard(
                                favorite: favorite,
                                onOpen: {
                                    store.openFavorite(favorite)
                                    routeDetailsPresented = store.route != nil
                                }
                            )
                            .frame(maxWidth: 760)
                            .frame(maxWidth: .infinity)
                            .listRowInsets(EdgeInsets(top: 6, leading: 20, bottom: 6, trailing: 20))
                            .listRowSeparator(.hidden)
                            .listRowBackground(Color.clear)
                            .swipeActions(edge: .trailing, allowsFullSwipe: false) {
                                Button(role: .destructive) {
                                    store.deleteFavorite(favorite)
                                } label: {
                                    Label("Удалить", systemImage: "minus.circle.fill")
                                }
                                .tint(.red)
                            }
                        }
                    }
                    .listStyle(.plain)
                    .scrollContentBackground(.hidden)
                }
            }
            .background(Color.metroBackground.ignoresSafeArea())
            .navigationTitle("Избранное")
            .navigationBarTitleDisplayMode(.inline)
            .sheet(isPresented: $routeDetailsPresented) {
                if let route = store.route {
                    RouteSummaryPanel(
                        route: route,
                    )
                    .environmentObject(store)
                    .padding(18)
                    .presentationDetents([.medium, .large])
                }
            }
        }
    }
}
