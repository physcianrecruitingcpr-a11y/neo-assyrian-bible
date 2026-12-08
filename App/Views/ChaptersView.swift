import SwiftUI

struct ChaptersView: View {
    @Environment(BibleStore.self) private var store
    let bookID: String

    private let columns = Array(repeating: GridItem(.flexible(), spacing: 10), count: 5)

    var body: some View {
        if let book = store.book(bookID) {
            ScrollView {
                VStack(alignment: .leading, spacing: 20) {
                    header(book)
                    LazyVGrid(columns: columns, spacing: 10) {
                        ForEach(book.chapters) { chapter in
                            NavigationLink(value: Route.chapter(bookID: book.id, number: chapter.number)) {
                                Text("\(chapter.number)")
                                    .font(.title3.weight(.semibold))
                                    .frame(maxWidth: .infinity, minHeight: 56)
                                    .background(.background, in: RoundedRectangle(cornerRadius: 12))
                                    .overlay(RoundedRectangle(cornerRadius: 12).stroke(.quaternary))
                            }
                            .buttonStyle(.plain)
                            .accessibilityLabel("Chapter \(chapter.number)")
                        }
                    }
                }
                .padding(20)
            }
            .background(Color(.systemGroupedBackground))
            .navigationTitle(book.nameEnglish)
            .navigationBarTitleDisplayMode(.inline)
        } else {
            ContentUnavailableView("Book not found", systemImage: "book.closed")
        }
    }

    private func header(_ book: Book) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(book.nameEnglish).font(.largeTitle.bold())
            if let syriac = book.nameSyriac {
                HStack(alignment: .firstTextBaseline, spacing: 10) {
                    Text(syriac).font(.syriac(size: 24)).foregroundStyle(Color.lapis)
                    if let roman = book.nameRoman {
                        Text(roman.capitalized).italic().foregroundStyle(.secondary)
                    }
                }
            }
            Text(book.hasAramaic ? "Aramaic, pronunciation and English" : "English only for now")
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
    }
}
