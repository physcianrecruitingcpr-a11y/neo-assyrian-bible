import Foundation
import Observation

/// Loads the bundled bible.json once and answers lookups.
@Observable
final class BibleStore {
    let books: [Book]
    private let byID: [String: Book]

    init(books: [Book]) {
        self.books = books.sorted { $0.order < $1.order }
        self.byID = Dictionary(uniqueKeysWithValues: books.map { ($0.id, $0) })
    }

    convenience init(bundle: Bundle = .main, resource: String = "bible") {
        self.init(books: BibleStore.loadBooks(bundle: bundle, resource: resource))
    }

    static func loadBooks(bundle: Bundle, resource: String) -> [Book] {
        do {
            guard let url = bundle.url(forResource: resource, withExtension: "json") else {
                throw CocoaError(.fileNoSuchFile)
            }
            return try decode(Data(contentsOf: url)).books
        } catch {
            assertionFailure("Could not load \(resource).json: \(error)")
            return []
        }
    }

    static func decode(_ data: Data) throws -> Bible {
        try JSONDecoder().decode(Bible.self, from: data)
    }

    func book(_ id: String) -> Book? { byID[id] }

    func books(in testament: Testament) -> [Book] {
        books.filter { $0.testament == testament }
    }

    /// The chapter after (or before) the given one, crossing into the next book.
    func neighbour(of bookID: String, chapter: Int, step: Int) -> Route? {
        guard let book = byID[bookID],
              let index = book.chapters.firstIndex(where: { $0.number == chapter }) else { return nil }
        let next = index + step
        if book.chapters.indices.contains(next) {
            return .chapter(bookID: bookID, number: book.chapters[next].number)
        }
        guard let bookIndex = books.firstIndex(where: { $0.id == bookID }) else { return nil }
        let otherIndex = bookIndex + step
        guard books.indices.contains(otherIndex) else { return nil }
        let other = books[otherIndex]
        guard let target = step > 0 ? other.chapters.first : other.chapters.last else { return nil }
        return .chapter(bookID: other.id, number: target.number)
    }
}
