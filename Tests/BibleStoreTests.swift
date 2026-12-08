import XCTest
@testable import NeoAssyrianBible

final class BibleStoreTests: XCTestCase {
    private func sampleStore() throws -> BibleStore {
        let bundle = Bundle(for: BibleStore.self)
        let url = try XCTUnwrap(bundle.url(forResource: "bible", withExtension: "json"))
        return BibleStore(books: try BibleStore.decode(Data(contentsOf: url)).books)
    }

    func testSampleDataLoads() throws {
        let store = try sampleStore()
        XCTAssertEqual(store.books.map(\.id), ["GEN", "JHN"])
        let john = try XCTUnwrap(store.book("JHN"))
        XCTAssertTrue(john.hasAramaic)
        XCTAssertEqual(john.chapter(1)?.verses.count, 3)
        XCTAssertNotNil(john.chapter(1)?.verses.first?.pronunciationSimple)
        XCTAssertFalse(try XCTUnwrap(store.book("GEN")).hasAramaic)
    }

    func testNeighbourCrossesBooks() throws {
        let store = try sampleStore()
        XCTAssertEqual(store.neighbour(of: "GEN", chapter: 1, step: 1), .chapter(bookID: "JHN", number: 1))
        XCTAssertNil(store.neighbour(of: "GEN", chapter: 1, step: -1))
        XCTAssertNil(store.neighbour(of: "JHN", chapter: 1, step: 1))
    }
}
