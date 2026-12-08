"""Run with:  python3 -I tools/tests/test_transliterate.py"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from transliterate import transliterate, transliterate_word  # noqa: E402

CASES = [
    # word, simple, scholarly
    ("ܫܠܵܡܵܐ", "shlama", "šlāmā"),            # peace / hello
    ("ܐܲܠܵܗܵܐ", "alaha", "alāhā"),            # God
    ("ܒܪܵܫܝܼܬ", "brasheet", "brāšīt"),        # in the beginning
    ("ܡܲܠܟ݂ܘܼܬ݂ܵܐ", "malkhoota", "malḵūtā"),   # kingdom
    ("ܒܹܝܬ݂ܵܐ", "beta", "bētā"),               # house
    ("ܝܼܫܘܿܥ", "eesho", "īšoʿ"),               # Jesus
    ("ܟ̈ܬ݂ܵܒ݂ܹܐ", "ktawe", "ktāwē"),            # books (plural dots are silent)
    ("ܟܬܵܒ̣ܵܐ", "ktawa", "ktāwā"),              # Urmia print: dot below = rukkakha
    ("ܐܲܒ̣ܪܵܗܵܡ", "awraham", "awrāhām"),       # Abraham
    ("ܗ݇ܘܵܐ", "wa", "wā"),                      # silent h (talqana)
    ("ܡ̈ܝܼܵܐ", "meeya", "mīyā"),               # water
]


class TransliterateTest(unittest.TestCase):
    def test_words(self):
        for word, simple, scholarly in CASES:
            with self.subTest(word=word):
                self.assertEqual(transliterate_word(word, "simple")[0], simple)
                self.assertEqual(transliterate_word(word, "scholarly")[0], scholarly)

    def test_unpointed_words_are_flagged(self):
        _, unpointed = transliterate("ܫܠܵܡܵܐ ܡܠܬܐ")
        self.assertEqual(unpointed, ["ܡܠܬܐ"])

    def test_punctuation(self):
        self.assertEqual(transliterate("ܫܠܵܡܵܐ܀")[0], "shlama.")


if __name__ == "__main__":
    unittest.main()
