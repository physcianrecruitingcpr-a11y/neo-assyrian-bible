import XCTest
@testable import NeoAssyrianBible

final class BibleStoreTests: XCTestCase {
    private func bundledStore() throws -> BibleStore {
        let bundle = Bundle(for: BibleStore.self)
        let url = try XCTUnwrap(bundle.url(forResource: "bible", withExtension: "json"))
        return BibleStore(books: try BibleStore.decode(Data(contentsOf: url)).books)
    }

    func testBundledBibleLoads() throws {
        let store = try bundledStore()
        XCTAssertEqual(store.books.count, 66)
        XCTAssertEqual(store.books.first?.id, "GEN")
        XCTAssertEqual(store.books.last?.id, "REV")

        let genesis = try XCTUnwrap(store.book("GEN"))
        XCTAssertTrue(genesis.hasAramaic)
        XCTAssertFalse(genesis.aramaicIsPartial)
        let verse = try XCTUnwrap(genesis.chapter(1)?.verses.first)
        XCTAssertNotNil(verse.aramaic)
        XCTAssertNotNil(verse.pronunciationSimple)
        XCTAssertTrue(verse.english.hasPrefix("In the beginning"))
    }

    func testNeighbourCrossesBooks() throws {
        let store = try bundledStore()
        XCTAssertEqual(store.neighbour(of: "GEN", chapter: 50, step: 1), .chapter(bookID: "EXO", number: 1))
        XCTAssertEqual(store.neighbour(of: "EXO", chapter: 1, step: -1), .chapter(bookID: "GEN", number: 50))
        XCTAssertNil(store.neighbour(of: "GEN", chapter: 1, step: -1))
        XCTAssertNil(store.neighbour(of: "REV", chapter: 22, step: 1))
    }
}
