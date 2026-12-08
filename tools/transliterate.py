"""Rule-based pronunciation guide for Assyrian Neo-Aramaic (Surith) in Syriac script.

Turns vowel-pointed East Syriac (Madnhaya) text into English letters, in two styles:

* ``simple``    - plain English letters a reader can sound out (kh, sh, ee, oo).
* ``scholarly`` - a standard romanisation with diacritics (ḥ, š, ā, ē, ī).

Accuracy limits (see docs/PRONUNCIATION.md):
* It is only as good as the vowel points. Unpointed words get consonants only
  and are reported as ``unpointed`` so they can be reviewed.
* It follows one standard (Urmia/"standard literary") pronunciation. Dialects
  such as Tyari, Nochiya or Iraqi Koine differ.
* Silent letters are recognised only when the text marks them (talqana line).
"""

from __future__ import annotations

import sys
import unicodedata
from dataclasses import dataclass, field

# --- Unicode code points --------------------------------------------------
ALAPH, BETH, GAMAL, DALATH, HE, WAW, ZAIN, HETH, TETH, YUDH = (
    "ܐ", "ܒ", "ܓ", "ܕ", "ܗ", "ܘ", "ܙ", "ܚ", "ܛ", "ܝ")
KAPH, LAMADH, MIM, NUN, SEMKATH, E, PE, SADHE, QAPH, RISH, SHIN, TAW = (
    "ܟ", "ܠ", "ܡ", "ܢ", "ܣ", "ܥ", "ܦ", "ܨ", "ܩ", "ܪ", "ܫ", "ܬ")

PTHAHA = {"ܰ", "ܱ", "ܲ"}          # a (short)
ZQAPHA = {"ܳ", "ܴ", "ܵ"}          # ā
ZLAMA_SHORT = {"ܶ", "ܷ", "ܸ"}     # rbasa / zlama pshiqa: short e/i
ZLAMA_LONG = {"ܹ"}                          # zlama qashya: ē
HBASA = {"ܺ", "ܻ", "ܼ"}           # dot below: ī after yudh, u after waw
ESASA = {"ܽ", "ܾ", "ܿ"}           # dot above (rwakha on waw): o
QUSHSHAYA = "݁"
RUKKAKHA = {"\u0742", "\u0323"}  # rukkakha; the Urmia print uses a plain dot below
SILENT_MARKS = {"݇", "݈", "̱", "̲", "̄"}   # talqana / linea occultans
MAJLESANA = {"̰", "̃", "͠"}       # tilde: borrowed sounds j, ch, zh
SYAME = "̈"                                 # plural dots: silent
IGNORED = {SYAME, "ܑ", "݀", "݃", "݄", "݅", "݆", "݉", "݊", "̇"}

# consonant -> (scholarly, simple)
CONS = {
    ALAPH: ("", ""), BETH: ("b", "b"), GAMAL: ("g", "g"), "ܔ": ("g", "g"), DALATH: ("d", "d"),
    "ܖ": ("d", "d"), HE: ("h", "h"), WAW: ("w", "w"), ZAIN: ("z", "z"), HETH: ("ḥ", "kh"),
    TETH: ("ṭ", "t"), "ܜ": ("ṭ", "t"), YUDH: ("y", "y"), "ܞ": ("y", "y"), KAPH: ("k", "k"),
    LAMADH: ("l", "l"), MIM: ("m", "m"), NUN: ("n", "n"), SEMKATH: ("s", "s"), "ܤ": ("s", "s"),
    E: ("ʿ", ""), PE: ("p", "p"), "ܧ": ("p", "p"), SADHE: ("ṣ", "s"), QAPH: ("q", "q"),
    RISH: ("r", "r"), SHIN: ("š", "sh"), TAW: ("t", "t"),
}
# letters softened by rukkakha (Assyrian values)
SOFT = {BETH: ("w", "w"), GAMAL: ("ġ", "gh"), KAPH: ("ḵ", "kh"), PE: ("f", "f"),
        DALATH: ("d", "d"), TAW: ("t", "t")}
# letters with majlesana (tilde) for borrowed sounds
BORROWED = {GAMAL: ("ǧ", "j"), KAPH: ("č", "ch"), ZAIN: ("ž", "zh"), SHIN: ("ž", "zh"), PE: ("f", "f")}

VOWELS = {  # name -> (scholarly, simple)
    "a": ("a", "a"), "ā": ("ā", "a"), "e": ("e", "e"), "ē": ("ē", "e"),
    "ī": ("ī", "ee"), "u": ("ū", "oo"), "o": ("o", "o"),
}


@dataclass
class Cluster:
    base: str
    marks: set = field(default_factory=set)

    @property
    def vowel(self) -> str | None:
        m = self.marks
        if self.base == WAW and m & HBASA:
            return "u"
        if self.base == WAW and m & ESASA:
            return "o"
        if self.base == YUDH and m & HBASA:
            return "ī"
        if m & ZQAPHA:
            return "ā"
        if m & PTHAHA:
            return "a"
        if m & ZLAMA_LONG:
            return "ē"
        if m & ZLAMA_SHORT:
            return "e"
        return None

    @property
    def second_vowel(self) -> str | None:
        """A vowel on a mater letter besides its own, as in ܡܝܼܵܐ (mīyā)."""
        m = self.marks
        if m & ZQAPHA:
            return "ā"
        if m & PTHAHA:
            return "a"
        if m & ZLAMA_LONG:
            return "ē"
        if m & ZLAMA_SHORT:
            return "e"
        return None

    @property
    def is_mater(self) -> bool:
        """waw/yudh that only spell a vowel (u, o, ī)."""
        return self.base in (WAW, YUDH) and self.vowel in ("u", "o", "ī")

    @property
    def silent(self) -> bool:
        return bool(self.marks & SILENT_MARKS)


def _clusters(word: str) -> list[Cluster]:
    out: list[Cluster] = []
    for ch in unicodedata.normalize("NFC", word):
        if ch in CONS:
            out.append(Cluster(ch))
        elif out and unicodedata.category(ch) == "Mn":
            out[-1].marks.add(ch)
        # anything else (punctuation inside a word, ZWJ) is dropped
    return out


def _consonant(c: Cluster, style: int) -> str:
    if c.marks & MAJLESANA and c.base in BORROWED:
        return BORROWED[c.base][style]
    if c.marks & RUKKAKHA and c.base in SOFT:
        return SOFT[c.base][style]
    return CONS[c.base][style]


def transliterate_word(word: str, style: str = "simple") -> tuple[str, bool]:
    """Return (pronunciation, pointed) for one Syriac word."""
    s = 0 if style == "scholarly" else 1
    cl = _clusters(word)
    if not cl:
        return word, True
    pointed = any(c.vowel for c in cl)
    out: list[str] = []
    prev_vowel: str | None = None
    for i, c in enumerate(cl):
        last = i == len(cl) - 1
        if c.silent:
            prev_vowel = None
            continue
        v = c.vowel
        if c.is_mater:
            # ܘܼ / ܘܿ / ܝܼ : the letter is a vowel, except word-initial ܝܼ after nothing = "ī"
            out.append(VOWELS[v][s])
            prev_vowel = v
            second = c.second_vowel
            if second:  # ܝܼܵ = ī + yā
                out.append(CONS[c.base][s] + VOWELS[second][s])
                prev_vowel = second
            continue
        if c.base == ALAPH and v is None:
            # vowel carrier with nothing on it: silent (e.g. final -ā spelled ܵܐ)
            prev_vowel = None
            continue
        if c.base == YUDH and v is None and prev_vowel in ("e", "ē") and not last:
            # ܹܝ spelling of ē: yudh only lengthens the vowel
            prev_vowel = None
            continue
        if c.base == YUDH and v is None and prev_vowel in ("e", "ē") and last:
            prev_vowel = None
            continue
        out.append(_consonant(c, s))
        if v:
            out.append(VOWELS[v][s])
        prev_vowel = v
    return "".join(out), pointed


def transliterate(text: str, style: str = "simple") -> tuple[str, list[str]]:
    """Transliterate a verse. Returns (pronunciation, unpointed_words)."""
    words, unpointed = [], []
    for token in text.split():
        core = token.strip("܀܁܂܃܄܅܆܇܈܉.,:;!?()«»\"'")
        lead = token[: token.find(core)] if core else ""
        trail = token[len(lead) + len(core):] if core else ""
        tr, ok = transliterate_word(core, style) if core else ("", True)
        if core and not ok and len(_clusters(core)) > 1:
            unpointed.append(core)
        words.append(_punct(lead) + tr + _punct(trail))
    return " ".join(w for w in words if w), unpointed


def _punct(p: str) -> str:
    return p.replace("܀", ".").replace("܁", ".").replace("܂", ",").replace("܃", ":").replace("܄", ":")


if __name__ == "__main__":
    style = sys.argv[1] if len(sys.argv) > 1 else "simple"
    for line in sys.stdin:
        print(transliterate(line.strip(), style)[0])
