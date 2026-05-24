import SwiftUI

struct ProfileInfoRow: View {
    let icon: String
    let title: String
    let text: String

    var body: some View {
        HStack(alignment: .top, spacing: 12) {
            Image(systemName: icon)
                .font(.title3)
                .frame(width: 34, height: 34)
                .symbolRenderingMode(.monochrome)
                .foregroundStyle(Color.metroAccent)
                .background(Color.metroAccent.opacity(0.10))
                .clipShape(Circle())
            VStack(alignment: .leading, spacing: 3) {
                Text(title)
                    .font(.headline)
                Text(text)
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            }
            Spacer(minLength: 0)
        }
        .padding(13)
        .background(Color.metroPanel)
        .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
    }
}
