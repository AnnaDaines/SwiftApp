import SwiftUI

#if os(iOS)
import UIKit
#elseif os(macOS)
import AppKit
#endif

extension Color {
    static let metroAccent = Color(red: 0.00, green: 0.36, blue: 0.82)
    static let metroRoute = Color(red: 0.93, green: 0.56, blue: 0.00)
    static let metroDestination = Color(red: 0.00, green: 0.50, blue: 0.28)

    static let metroBackground = Color(platformBackground)
    static let metroMapWash = Color(platformMapWash)
    static let metroSurface = Color(platformSurface)
    static let metroPanel = Color(platformPanel)
    
    static let metroDanger = Color(red: 0.78, green: 0.10, blue: 0.12)

    init(hex: String) {
        let clean = hex.replacingOccurrences(of: "#", with: "")
        let scanner = Scanner(string: clean)
        var rgb: UInt64 = 0
        scanner.scanHexInt64(&rgb)
        self.init(
            red: Double((rgb >> 16) & 0xFF) / 255,
            green: Double((rgb >> 8) & 0xFF) / 255,
            blue: Double(rgb & 0xFF) / 255
        )
    }
}

#if os(iOS)
private let platformBackground = UIColor.systemGroupedBackground
private let platformMapWash = UIColor.secondarySystemGroupedBackground
private let platformSurface = UIColor.systemBackground
private let platformPanel = UIColor.secondarySystemGroupedBackground
#else
private let platformBackground = NSColor.windowBackgroundColor
private let platformMapWash = NSColor.controlBackgroundColor
private let platformSurface = NSColor.textBackgroundColor
private let platformPanel = NSColor.unemphasizedSelectedContentBackgroundColor
#endif
