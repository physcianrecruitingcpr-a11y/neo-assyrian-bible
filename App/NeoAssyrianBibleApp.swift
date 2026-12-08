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
    @State private var path: [Route] = ScreenshotSetup.initialPath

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

/// Debug-only launch arguments used by CI to open a screen for App Store screenshots:
///   -screenshotRoute books|GEN|GEN.1|settings   -screenshotTestament OT|NT
enum ScreenshotSetup {
    static var initialPath: [Route] {
        #if DEBUG
        let route = UserDefaults.standard.string(forKey: "screenshotRoute") ?? ""
        if route == "settings" { return [.settings] }
        let parts = route.split(separator: ".").map(String.init)
        if parts.count == 1, !parts[0].isEmpty, parts[0] != "books" { return [.book(parts[0])] }
        if parts.count == 2, let chapter = Int(parts[1]) {
            return [.book(parts[0]), .chapter(bookID: parts[0], number: chapter)]
        }
        #endif
        return []
    }

    static var initialTestament: Testament {
        #if DEBUG
        if let raw = UserDefaults.standard.string(forKey: "screenshotTestament"),
           let testament = Testament(rawValue: raw) {
            return testament
        }
        #endif
        return .newTestament
    }
}
