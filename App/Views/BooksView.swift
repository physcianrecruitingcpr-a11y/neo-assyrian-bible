import SwiftUI

struct BooksView: View {
    @Environment(BibleStore.self) private var store
    @State private var testament: Testament = .newTestament
    @State private var query = ""

    private var books: [Book] {
        let list = store.books(in: testament)
        guard !query.isEmpty else { return list }
        return list.filter {
            $0.nameEnglish.localizedCaseInsensitiveContains(query)
                || ($0.nameRoman?.localizedCaseInsensitiveContains(query) ?? false)
                || ($0.nameSyriac?.contains(query) ?? false)
        }
    }

    var body: some View {
        List {
            Section {
                Picker("Testament", selection: $testament) {
                    ForEach(Testament.allCases) { Text($0.title).tag($0) }
                }
                .pickerStyle(.segmented)
                .listRowBackground(Color.clear)
                .listRowInsets(EdgeInsets())
            }
            Section {
                ForEach(books) { book in
                    NavigationLink(value: Route.book(book.id)) {
                        BookRow(book: book)
                    }
                }
            } footer: {
                if testament == .oldTestament {
                    Text("Only Psalms has a Neo-Aramaic text today. Other books show English with “Aramaic not yet available”.")
                }
            }
        }
        .searchable(text: $query, prompt: "Search books")
        .navigationTitle("Neo-Assyrian Bible Translated")
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItem(placement: .topBarTrailing) {
                NavigationLink(value: Route.settings) {
                    Image(systemName: "gearshape")
                }
                .accessibilityLabel("Settings")
            }
        }
    }
}

private struct BookRow: View {
    let book: Book

    var body: some View {
        HStack(alignment: .center, spacing: 12) {
            VStack(alignment: .leading, spacing: 2) {
                Text(book.nameEnglish).font(.body.weight(.medium))
                Text(book.hasAramaic ? "\(book.chapters.count) chapters" : "English only for now")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
            Spacer()
            if let syriac = book.nameSyriac {
                Text(syriac)
                    .font(.syriac(size: 20))
                    .foregroundStyle(Color.lapis)
                    .environment(\.layoutDirection, .rightToLeft)
            }
        }
        .padding(.vertical, 4)
    }
}
