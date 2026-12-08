# Neo-Assyrian Bible Translated

*Assyrian/Chaldean*: a free, open-source iPhone and iPad Bible that shows each verse in
Assyrian Neo-Aramaic (Surith, in Syriac script), with an English-letter pronunciation
guide so anyone can sound it out, and the English text underneath.

Read by book, then chapter, then verse by verse. Each layer (Aramaic, pronunciation,
English) can be turned on or off.

> **Status:** early scaffold. The bundled `App/Resources/bible.json` is **sample data**
> (Genesis 1:1–3 and John 1:1–3, with Classical Syriac as placeholder Aramaic).
> Build the real data with the steps below.

## Open in Xcode

1. Install [XcodeGen](https://github.com/yonaskolb/XcodeGen): `brew install xcodegen`
2. Run `xcodegen` in this folder. It creates `NeoAssyrianBible.xcodeproj`.
3. Open the project and run it on an iPhone simulator (iOS 17 or later).

### Syriac font

Download `NotoSansSyriacEastern-Regular.ttf` from
[Noto fonts](https://github.com/notofonts/syriac/releases) (SIL Open Font License) and put it in
`App/Resources/Fonts/`. Without it the app uses the system's Syriac font.

## Build the real Bible data

```sh
# 1. Download the USFM zips from eBible.org into ./sources (ignored by git):
#    https://ebible.org/Scriptures/aii_usfm.zip       Assyrian Neo-Aramaic NT + Psalms
#    https://ebible.org/Scriptures/engwebp_usfm.zip   World English Bible
# 2. Unzip each into its own folder, then:
python3 -I tools/build_bible.py --aramaic sources/aii --english sources/engwebp \
    --out App/Resources/bible.json
```

The script pairs verses by reference, prints any verse that is missing on one side, and adds
the pronunciation guide in both styles.

## Tests

```sh
python3 -I tools/tests/test_transliterate.py
python3 -I tools/tests/test_build.py
```

App tests (`Tests/`) run from Xcode with ⌘U.

## Layout

| Path | What |
| --- | --- |
| `App/Models/Bible.swift` | Book, Chapter, Verse |
| `App/Data/BibleStore.swift` | Loads `bible.json`, finds next and previous chapters |
| `App/Views/` | Books, Chapters, Reader, Settings screens |
| `tools/transliterate.py` | Pronunciation guide generator |
| `tools/build_bible.py` | Merges Aramaic and English USFM into `bible.json` |
| `docs/` | Sources and licences, how the pronunciation works |

## Licences

App code: MIT (see `LICENSE`). Bible texts keep their own licences: see
[docs/SOURCES.md](docs/SOURCES.md). The Neo-Aramaic text is licensed for **non-commercial use
only, without changes**, so the app must stay free and the text must be shown exactly as published.
