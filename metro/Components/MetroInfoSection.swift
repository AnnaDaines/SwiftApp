import SwiftUI

struct MetroInfoSection<Content: View>: View {
    let title: String
    let icon: String
    let content: Content

    init(title: String, icon: String, @ViewBuilder content: () -> Content) {
        self.title = title
        self.icon = icon
        self.content = content()
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 8) {
                Image(systemName: icon)
                    .symbolRenderingMode(.monochrome)
                    .foregroundStyle(Color.metroAccent)
                    .frame(width: 24)
                Text(title)
                    .font(.headline)
            }
            content
        }
        .padding(16)
    }
}
