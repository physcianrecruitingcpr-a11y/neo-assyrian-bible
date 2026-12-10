import SwiftUI
import UIKit

struct ReaderView: View {
    @Environment(BibleStore.self) private var store
    let bookID: String
    let chapterNumber: Int
    @Binding var path: [Route]

    @AppStorage(SettingsKey.showAramaic) private var showAramaic = true
    @AppStorage(SettingsKey.showPronunciation) private var showPronunciation = true
    @AppStorage(SettingsKey.showEnglish) private var showEnglish = true
    @AppStorage(SettingsKey.lastReadBook) private var lastReadBook = ""
    @AppStorage(SettingsKey.lastReadChapter) private var lastReadChapter = 0

    var body: some View {
        if let book = store.book(bookID), let chapter = book.chapter(chapterNumber) {
            ScrollViewReader { proxy in
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 0) {
                    LayerToggles(showAramaic: $showAramaic,
                                 showPronunciation: $showPronunciation,
                                 showEnglish: $showEnglish)
                        .padding(.bottom, 8)
                        .id(0)
                    if !book.hasAramaic || chapter.verses.contains(where: { $0.aramaic == nil }) {
                        Label(book.hasAramaic ? "Some verses here don’t have Aramaic yet" : "Aramaic not yet available for this book",
                              systemImage: "info.circle")
                            .font(.footnote)
                            .foregroundStyle(.secondary)
                            .padding(.vertical, 8)
                    }
                    ForEach(chapter.verses) { verse in
                        VerseRow(verse: verse)
                            .id(verse.number)
                        Divider()
                    }
                }
                .padding(.horizontal, 20)
            }
            #if DEBUG
            .onReceive(NotificationCenter.default.publisher(for: DemoTour.scrollNotification)) { note in
                guard let verse = note.object as? Int else { return }
                withAnimation(.easeInOut(duration: 1.2)) {
                    proxy.scrollTo(verse, anchor: .top)
                }
            }
            #endif
            }
            .navigationTitle("\(book.nameEnglish) \(chapter.number)")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    NavigationLink(value: Route.settings) { Image(systemName: "gearshape") }
                        .accessibilityLabel("Settings")
                }
                ToolbarItemGroup(placement: .bottomBar) {
                    Button("Previous", systemImage: "chevron.left") { go(-1) }
                        .disabled(store.neighbour(of: bookID, chapter: chapterNumber, step: -1) == nil)
                    Spacer()
                    Button("Next", systemImage: "chevron.right") { go(1) }
                        .disabled(store.neighbour(of: bookID, chapter: chapterNumber, step: 1) == nil)
                }
            }
            .onAppear {
                lastReadBook = bookID
                lastReadChapter = chapterNumber
            }
        } else {
            ContentUnavailableView("Chapter not found", systemImage: "book.closed")
        }
    }

    /// Replace the current chapter in the stack, so Back still returns to the chapter list.
    private func go(_ step: Int) {
        guard let route = store.neighbour(of: bookID, chapter: chapterNumber, step: step) else { return }
        if !path.isEmpty { path.removeLast() }
        path.append(route)
    }
}

private struct LayerToggles: View {
    @Binding var showAramaic: Bool
    @Binding var showPronunciation: Bool
    @Binding var showEnglish: Bool

    var body: some View {
        HStack(spacing: 8) {
            Toggle("Aramaic", isOn: $showAramaic)
            Toggle("Pronunciation", isOn: $showPronunciation)
            Toggle("English", isOn: $showEnglish)
        }
        .toggleStyle(.button)
        .buttonBorderShape(.capsule)
        .font(.subheadline.weight(.medium))
        .padding(.top, 8)
    }
}

struct VerseRow: View {
    let verse: Verse

    @AppStorage(SettingsKey.showAramaic) private var showAramaic = true
    @AppStorage(SettingsKey.showPronunciation) private var showPronunciation = true
    @AppStorage(SettingsKey.showEnglish) private var showEnglish = true
    @AppStorage(SettingsKey.pronunciationStyle) private var style = PronunciationStyle.simple.rawValue
    @AppStorage(SettingsKey.textScale) private var textScale = 1.0

    private var pronunciation: String? {
        style == PronunciationStyle.scholarly.rawValue ? verse.pronunciation : verse.pronunciationSimple
    }

    var body: some View {
        HStack(alignment: .firstTextBaseline, spacing: 12) {
            Text("\(verse.number)")
                .font(.caption.weight(.bold))
                .foregroundStyle(Color.lapis)
                .frame(width: 24, alignment: .leading)
            VStack(alignment: .leading, spacing: 8) {
                if showAramaic, let aramaic = verse.aramaic {
                    Text(aramaic)
                        .font(.syriac(size: 22 * textScale))
                        .lineSpacing(6)
                        .multilineTextAlignment(.trailing)
                        .frame(maxWidth: .infinity, alignment: .trailing)
                }
                if showPronunciation, let pronunciation {
                    Text(pronunciation)
                        .font(.system(size: 15 * textScale).italic())
                        .foregroundStyle(Color.lapis)
                }
                if showEnglish {
                    Text(verse.english)
                        .font(.system(size: 17 * textScale))
                }
            }
        }
        .padding(.vertical, 14)
        .textSelection(.enabled)
        .contextMenu {
            Button("Copy verse", systemImage: "doc.on.doc") {
                UIPasteboard.general.string = [verse.aramaic, pronunciation, verse.english]
                    .compactMap { $0 }.joined(separator: "\n")
            }
        }
        .accessibilityElement(children: .combine)
    }
}
