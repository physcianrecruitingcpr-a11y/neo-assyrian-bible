# How the pronunciation guide works

`tools/transliterate.py` reads each word letter by letter, with the vowel marks on each letter,
and writes English letters in two styles.

| Mark | Name | Simple | Scholarly |
| --- | --- | --- | --- |
| ܵ | zqapa | a | ā |
| ܲ | ptakha | a | a |
| ܹ | zlama qashya | e | ē |
| ܸ | zlama pshiqa | e | e |
| ܝܼ | khwasa | ee | ī |
| ܘܼ | rwasa | oo | ū |
| ܘܿ | rwakha | o | o |
| ◌݂ or ◌̣ | rukkakha (softening; the Urmia print uses a dot below) | ܒ→w, ܟ→kh, ܓ→gh, ܦ→f | ḇ→w, ḵ, ġ, f |
| ◌̰ | majlesana (borrowed sounds) | ܓ→j, ܟ→ch, ܙ→zh | ǧ, č, ž |
| ◌݇ | talqana (silent letter) | skipped | skipped |
| ◌̈ | syame (plural dots) | silent | silent |

Consonants in simple style: ܚ kh, ܫ sh, ܛ t, ܨ s, ܥ (silent). Scholarly style: ḥ, š, ṭ, ṣ, ʿ.

## Accuracy limits

* **Vowel points decide everything.** A fully pointed word comes out close to exact. A word with no
  points gets consonants only; the build counts these per verse (`unpointedWords`) for review.
* **One standard pronunciation.** It follows the standard literary (Urmia-based) reading. Tyari,
  Nochiya, Iraqi Koine and other dialects differ, for example in how ܬ, ܕ and ܟ are said.
* **Silent letters** are skipped only when marked. Unmarked silent letters are pronounced.
* **Stress** is not shown.

A native speaker should review the most common words before release. Corrections can go in an
exceptions list in `transliterate.py`.
