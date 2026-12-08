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

## Run it on your Mac (no coding needed)

1. On this GitHub page, click the green **Code** button, then **Download ZIP**.
2. Open your **Downloads** folder and double-click the ZIP to unzip it.
3. In the unzipped folder, double-click **NeoAssyrianBible.xcodeproj** (the blue icon).
   Xcode 16 or newer opens it.
4. At the top of the Xcode window, pick an iPhone simulator (for example "iPhone 16").
5. Press the **▶ Play** button (or ⌘R). The app opens in a simulated iPhone.

To put it on your own iPhone, plug it in, choose it in step 4, and in Xcode go to the
**NeoAssyrianBible** target → **Signing & Capabilities** → choose your Apple ID as the **Team**.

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
