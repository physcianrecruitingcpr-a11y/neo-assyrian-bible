import Foundation

/// The whole bundled Bible, as written by tools/build_bible.py.
struct Bible: Codable {
    let books: [Book]
}

enum Testament: String, Codable, CaseIterable, Identifiable {
    case oldTestament = "OT"
    case newTestament = "NT"

    var id: String { rawValue }
    var title: String { self == .oldTestament ? "Old Testament" : "New Testament" }
}

struct Book: Codable, Identifiable {
    /// USFM book code, e.g. "JHN".
    let id: String
    /// Canonical position, 1–66.
    let order: Int
    let testament: Testament
    let nameEnglish: String
    let nameSyriac: String?
    let nameRoman: String?
    /// False where no Neo-Aramaic text exists yet (most of the Old Testament).
    let hasAramaic: Bool
    let chapters: [Chapter]

    /// True when only some verses have Aramaic yet (the book is still being typed up).
    var aramaicIsPartial: Bool {
        hasAramaic && chapters.contains { $0.verses.contains { $0.aramaic == nil } }
    }

    func chapter(_ number: Int) -> Chapter? {
        chapters.first { $0.number == number }
    }
}

struct Chapter: Codable, Identifiable {
    let number: Int
    let verses: [Verse]

    var id: Int { number }
}

struct Verse: Codable, Identifiable {
    let number: Int
    let english: String
    /// Neo-Aramaic in Syriac script, exactly as published.
    let aramaic: String?
    /// Scholarly pronunciation guide (ā, ē, š, ḥ …), generated.
    let pronunciation: String?
    /// Plain-letter pronunciation guide (a, e, sh, kh …), generated.
    let pronunciationSimple: String?
    /// How many words had no vowel points, so their pronunciation is a guess.
    let unpointedWords: Int?

    var id: Int { number }
}

/// A place in the navigation stack.
enum Route: Hashable {
    case book(String)
    case chapter(bookID: String, number: Int)
    case settings
    case sources
}
