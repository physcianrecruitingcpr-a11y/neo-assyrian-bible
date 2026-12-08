# Neo-Assyrian Bible Translated

*Assyrian/Chaldean*: a free, open-source iPhone and iPad Bible that shows each verse in
Assyrian Neo-Aramaic (Surith, in Syriac script), with an English-letter pronunciation
guide so anyone can sound it out, and the English text underneath.

Read by book, then chapter, then verse by verse. Each layer (Aramaic, pronunciation,
English) can be turned on or off.

Everything in it is free to use and share: the app code is MIT, the Aramaic is the public-domain
1893 Urmia Bible, and the English is the public-domain World English Bible.

> **Status:** early version. Aramaic is in for Genesis, Exodus, Ruth, Jonah, Malachi, Philemon and
> Jude, and part of Psalms and Matthew, as far as the 1893 text has been typed up. All 66 books
> are there in English. See [docs/SOURCES.md](docs/SOURCES.md).

## Open in Xcode

1. Install [XcodeGen](https://github.com/yonaskolb/XcodeGen): `brew install xcodegen`
2. Run `xcodegen` in this folder. It creates `NeoAssyrianBible.xcodeproj`.
3. Open the project and run it on an iPhone simulator (iOS 17 or later).

The app bundles the Noto Sans Syriac Eastern font (SIL Open Font License, see
`docs/licenses/`) so the Aramaic looks the same on every device.

## Update the Bible data

```sh
git clone --depth 1 https://github.com/abrahameishow/assyrian-bible-api sources/urmia
git clone --depth 1 https://github.com/TehShrike/world-english-bible sources/web
python3 -I tools/import_urmia.py --urmia sources/urmia --web sources/web/json \
    --out App/Resources/bible.json
```

The script pairs verses by number, adds the pronunciation guide in both styles, and prints how
many verses of each book have Aramaic. `tools/build_bible.py` does the same for any Bible in USFM
format, in case another openly licensed Aramaic text appears.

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
| `tools/import_urmia.py` | Builds `bible.json` from the Urmia Bible and the World English Bible |
| `tools/build_bible.py` | Same, for Bibles in USFM format |
| `docs/` | Sources and licences, how the pronunciation works |

## Licences

App code: MIT (see `LICENSE`). Bible texts: public domain, with the digital Urmia text under MIT.
Details in [docs/SOURCES.md](docs/SOURCES.md).
