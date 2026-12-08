import SwiftUI

@main
struct NeoAssyrianBibleApp: App {
    @State private var store = BibleStore()

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environment(store)
        }
    }
}

struct ContentView: View {
    @State private var path: [Route] = []

    var body: some View {
        NavigationStack(path: $path) {
            BooksView()
                .navigationDestination(for: Route.self) { route in
                    switch route {
                    case .book(let id):
                        ChaptersView(bookID: id)
                    case .chapter(let id, let number):
                        ReaderView(bookID: id, chapterNumber: number, path: $path)
                    case .settings:
                        SettingsView()
                    }
                }
        }
        .tint(.lapis)
    }
}

extension Color {
    /// Accent colour from the schematics (#2B5BA8).
    static let lapis = Color(red: 0x2B / 255, green: 0x5B / 255, blue: 0xA8 / 255)
}
