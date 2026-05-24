import SwiftUI

struct RootView: View {
    @EnvironmentObject private var store: MetroAppStore

    var body: some View {
        if store.profile?.completedOnboarding == true {
            MainMetroView()
        } else {
            OnboardingView()
        }
    }
}
