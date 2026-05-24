import SwiftUI

struct SearchScreen: View {
    @EnvironmentObject private var store: MetroAppStore

    var body: some View {
        NavigationStack {
            VStack(spacing: 12) {
                searchField
                    .padding(.horizontal, 16)
                    .padding(.top, 12)

                ScrollView {
                    LazyVStack(spacing: 8) {
                        ForEach(store.searchResults) { item in
                            StationSearchRow(item: item)
                                .contentShape(Rectangle())
                                .onTapGesture { store.selectEndpointStation(item.station) }
                        }
                    }
                    .padding(.horizontal, 16)
                    .padding(.bottom, 16)
                }
                .scrollIndicators(.hidden)
                .accessibilityIdentifier(AccessibilityID.searchList)
            }
            .sheet(item: $store.selectedStation) { station in
                StationDetailsView(station: station)
                    .environmentObject(store)
                    .presentationDetents([.medium, .large])
            }
            .background(Color.metroBackground.ignoresSafeArea())
            .navigationTitle("Поиск")
            .navigationBarTitleDisplayMode(.inline)
        }
    }

    private var searchField: some View {
        HStack(spacing: 10) {
            Image(systemName: "magnifyingglass")
                .font(.system(size: 15, weight: .semibold))
                .foregroundStyle(.secondary)

            TextField("Станция", text: $store.query)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()

            if !store.query.isEmpty {
                Button {
                    store.query = ""
                } label: {
                    Image(systemName: "xmark.circle.fill")
                        .font(.system(size: 15, weight: .semibold))
                }
                .buttonStyle(.plain)
                .foregroundStyle(.tertiary)
            }
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 11)
        .metroGlassPanel(cornerRadius: 18)
    }
}
