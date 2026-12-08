import SwiftUI

/// Keys for settings kept with @AppStorage.
enum SettingsKey {
    static let showAramaic = "showAramaic"
    static let showPronunciation = "showPronunciation"
    static let showEnglish = "showEnglish"
    static let pronunciationStyle = "pronunciationStyle"
    static let textScale = "textScale"
    static let lastReadBook = "lastReadBook"
    static let lastReadChapter = "lastReadChapter"
}

enum PronunciationStyle: String, CaseIterable, Identifiable {
    case simple, scholarly
    var id: String { rawValue }
    var title: String { self == .simple ? "Simple (brasheet, khda)" : "Scholarly (brāšīt, ḥdā)" }
}

extension Font {
    /// East Syriac (Madnhaya) font. Falls back to the system font if the
    /// bundled Noto Sans Syriac Eastern font has not been added yet.
    static func syriac(size: CGFloat) -> Font {
        .custom("Noto Sans Syriac Eastern", size: size, relativeTo: .title3)
    }
}
