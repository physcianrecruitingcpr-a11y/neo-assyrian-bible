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
                    case .sources:
                        SourcesView()
                    }
                }
        }
        .tint(.lapis)
        #if DEBUG
        .task { await DemoTour.runIfRequested(path: $path) }
        #endif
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

#if DEBUG
/// Debug-only scripted walk through the app, used by CI to record a demo video:
///   -demoTour YES -screenshotTestament OT
@MainActor
enum DemoTour {
    static let scrollNotification = Notification.Name("DemoTourScroll")

    static func runIfRequested(path: Binding<[Route]>) async {
        guard UserDefaults.standard.bool(forKey: "demoTour") else { return }
        let defaults = UserDefaults.standard
        for key in [SettingsKey.showAramaic, SettingsKey.showPronunciation, SettingsKey.showEnglish] {
            defaults.set(true, forKey: key)
        }
        defaults.set(PronunciationStyle.simple.rawValue, forKey: SettingsKey.pronunciationStyle)
        defaults.set(1.0, forKey: SettingsKey.textScale)

        func wait(_ seconds: Double) async { try? await Task.sleep(for: .seconds(seconds)) }
        func scroll(to verse: Int) { NotificationCenter.default.post(name: scrollNotification, object: verse) }

        await wait(3)                                            // book list
        path.wrappedValue = [.book("GEN")]; await wait(3)        // chapter grid
        path.wrappedValue.append(.chapter(bookID: "GEN", number: 1)); await wait(4)
        withAnimation { scroll(to: 4) }; await wait(3)
        withAnimation { scroll(to: 9) }; await wait(3)
        withAnimation { scroll(to: 0) }; await wait(2)
        defaults.set(false, forKey: SettingsKey.showPronunciation); await wait(2.5)
        defaults.set(false, forKey: SettingsKey.showEnglish); await wait(2.5)
        defaults.set(true, forKey: SettingsKey.showPronunciation)
        defaults.set(true, forKey: SettingsKey.showEnglish); await wait(2.5)
        path.wrappedValue = [.book("GEN"), .chapter(bookID: "GEN", number: 2)]; await wait(3.5)  // Next chapter
        withAnimation { scroll(to: 7) }; await wait(3)
        path.wrappedValue.append(.settings); await wait(3)
        defaults.set(PronunciationStyle.scholarly.rawValue, forKey: SettingsKey.pronunciationStyle); await wait(2.5)
        defaults.set(1.3, forKey: SettingsKey.textScale); await wait(2)
        defaults.set(PronunciationStyle.simple.rawValue, forKey: SettingsKey.pronunciationStyle)
        defaults.set(1.0, forKey: SettingsKey.textScale); await wait(2)
        path.wrappedValue.append(.sources); await wait(4)
        path.wrappedValue = []; await wait(2)                    // back to the book list
        path.wrappedValue = [.book("JON"), .chapter(bookID: "JON", number: 1)]; await wait(4)
        path.wrappedValue = []; await wait(3)
    }
}
#endif
