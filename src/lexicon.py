"""The lexicon, together with the simulated morphological analyser.

The project description lets us assume that a morphological analyser and
disambiguator run before the parser. This module plays that role. It turns
a compact source lexicon (``lexicon/*.lex``) into a full-form lexicon:

    surface word -> [(Penn Treebank tag, lemma, morphological analysis, features)]

Source files
------------
``closed_class.lex``  one line per word form:  ``word TAG feat=val ...``
``nouns.lex``         ``lemma [pl=FORM] feat=val ...``  -> NN, NNS
``verbs.lex``         ``lemma [3sg= past= ppart= ing=] [dbl] feat=val ...``
                      -> VB, VBP, VBZ, VBD, VBN, VBG
``adjectives.lex``    ``lemma [grade] [comp= sup=] [dbl] feat=val ...``  -> JJ (JJR, JJS)
``adverbs.lex``       ``word TAG feat=val ...`` (same format as closed class)
``proper_nouns.lex``  ``word TAG feat=val ...``

Regular inflections are produced by spelling rules. Irregular forms are
listed explicitly. Morphological analyses use abstract morphemes, e.g.
``friends -> friend+s``, ``watched -> watch+ed`` (past) or ``watch+en``
(past participle), ``went -> go+ed``, ``going -> go+ing``.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List

from .features import Feats, Var, format_feats, parse_feats

# Default features per Penn Treebank tag. Features given on a lexicon line
# override these. Every feature a grammar rule checks for a category gets a
# default here, so an unspecified feature never matches by accident.
NON3SG = "1sg|2sg|1pl|2pl|3pl"
TAG_DEFAULTS: Dict[str, str] = {
    "NN":   "num=sg agr=3sg case=nom|acc count=count sem=loc|dir tmpn=no",
    "NNS":  "num=pl agr=3pl case=nom|acc count=count sem=loc|dir tmpn=no",
    "NNP":  "num=sg agr=3sg case=nom|acc sem=loc|dir",
    "NNPS": "num=pl agr=3pl case=nom|acc sem=loc|dir",
    "PRP":  "sem=loc|dir",
    "DT":   "num=sg|pl count=count|mass tmp=no",
    "PDT":  "num=sg|pl",
    "CD":   "num=pl",
    "VB":   "vform=base aux=no mot=no subcat=none pcomp=none",
    "VBP":  f"vform=fin tense=pres agr={NON3SG} aux=no mot=no subcat=none pcomp=none",
    "VBZ":  "vform=fin tense=pres agr=3sg aux=no mot=no subcat=none pcomp=none",
    "VBD":  "vform=fin tense=past aux=no mot=no subcat=none pcomp=none",
    "VBN":  "vform=en aux=no mot=no subcat=none pcomp=none",
    "VBG":  "vform=ing aux=no mot=no subcat=none pcomp=none",
    "JJ":   "tmp=no quant=no",
    "RB":   "rt=manner",
    "IN":   "pt=other",
    "TO":   "pt=dir",
    "WP":   "case=nom|acc agr=3sg",
}

# a/an agreement: tags whose words can follow a determiner, and spelling exceptions
INIT_TAGS = {"NN", "NNS", "JJ", "JJR", "JJS", "RB", "RBR", "RBS", "CD"}
VOWEL_SOUND = ("hour", "honest", "honour", "honor", "heir")
CONSONANT_SOUND = ("uni", "use", "usu", "eu", "one", "once")


def initial_sound(word: str) -> str:
    """'v' if the word starts with a vowel sound (takes "an"), else 'c'."""
    w = word.lower()
    if w.startswith(VOWEL_SOUND):
        return "v"
    if w.startswith(CONSONANT_SOUND):
        return "c"
    return "v" if w[:1] in "aeiou" else "c"


ALWAYS_SEM = frozenset({"other", "of", "cmp"})
VERB_FORMS = ("3sg", "past", "ppart", "ing")
NOUN_FORMS = ("pl",)
ADJ_FORMS = ("comp", "sup")
FLAGS = ("dbl", "grade", "nopl")


@dataclass(frozen=True)
class LexEntry:
    word: str
    tag: str
    lemma: str
    morph: str
    feats: Feats

    def __str__(self) -> str:
        return f"{self.word}\t{self.tag}\t{self.morph}\t{format_feats(self.feats)}"


# --------------------------------------------------------------- spelling
def _cy(w: str) -> bool:
    return bool(re.search(r"[^aeiou]y$", w))


def plural(w: str) -> str:
    if re.search(r"(s|x|z|ch|sh)$", w):
        return w + "es"
    if _cy(w):
        return w[:-1] + "ies"
    return w + "s"


def third_sg(w: str) -> str:
    if re.search(r"(s|x|z|ch|sh|o)$", w):
        return w + "es"
    if _cy(w):
        return w[:-1] + "ies"
    return w + "s"


def past(w: str, dbl: bool = False) -> str:
    if w.endswith("e"):
        return w + "d"
    if _cy(w):
        return w[:-1] + "ied"
    return w + (w[-1] if dbl else "") + "ed"


def ing(w: str, dbl: bool = False) -> str:
    if w.endswith("ie"):
        return w[:-2] + "ying"
    if w.endswith("e") and not w.endswith(("ee", "ye", "oe")) and w != "be":
        return w[:-1] + "ing"
    return w + (w[-1] if dbl else "") + "ing"


def comparative(w: str, suffix: str, dbl: bool = False) -> str:
    if w.endswith("e"):
        return w + suffix[1:]
    if _cy(w):
        return w[:-1] + "i" + suffix
    return w + (w[-1] if dbl else "") + suffix


# ---------------------------------------------------------------- lexicon
class Lexicon:
    def __init__(self) -> None:
        self.entries: Dict[str, List[LexEntry]] = {}

    def add(self, word: str, tag: str, lemma: str, morph: str, feat_text: str = "") -> None:
        feats = parse_feats(TAG_DEFAULTS.get(tag, ""))
        feats.update(parse_feats(feat_text))
        if any(isinstance(v, Var) for v in feats.values()):
            raise ValueError(f"variables are not allowed in the lexicon: {word}")
        if "sem" in feats:
            # sem lists the PP types a noun can head; the purely functional
            # types (other, of, cmp) are compatible with every noun.
            feats["sem"] = feats["sem"] | ALWAYS_SEM  # type: ignore[operator]
        if tag in INIT_TAGS and "init" not in feats:
            feats["init"] = frozenset([initial_sound(word)])
        if tag in ("IN", "TO") and "pf" not in feats:
            feats["pf"] = frozenset([word.lower()])
        if tag == "CC" and "ctype" not in feats:
            feats["ctype"] = frozenset([word.lower()])
        entry = LexEntry(word, tag, lemma, morph, feats)  # type: ignore[arg-type]
        bucket = self.entries.setdefault(word.lower(), [])
        if all((e.tag, e.feats) != (tag, entry.feats) for e in bucket):
            bucket.append(entry)

    def lookup(self, word: str) -> List[LexEntry]:
        return self.entries.get(word.lower(), [])

    def __contains__(self, word: str) -> bool:
        return word.lower() in self.entries

    def __iter__(self) -> Iterable[LexEntry]:
        for bucket in self.entries.values():
            yield from bucket

    def __len__(self) -> int:
        return sum(len(b) for b in self.entries.values())

    # --------------------------------------------------------- loading
    @staticmethod
    def _lines(path: Path):
        for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.split("#", 1)[0].strip()
            if line:
                yield lineno, line.split()

    @staticmethod
    def _split(tokens: List[str], form_keys: Iterable[str]):
        forms, flags, feats, extra = {}, set(), [], {}
        for tok in tokens:
            key, _, val = tok.partition("=")
            if key in form_keys and val:
                forms[key] = val
            elif tok in FLAGS:
                flags.add(tok)
            elif key in ("lemma", "morph"):
                extra[key] = val
            else:
                feats.append(tok)
        return forms, flags, " ".join(feats), extra

    def load_word_list(self, path: Path) -> None:
        """``word TAG feats...`` lines (closed class, adverbs, proper nouns)."""
        for lineno, toks in self._lines(path):
            if len(toks) < 2:
                raise ValueError(f"{path}:{lineno}: expected 'word TAG ...'")
            word, tag = toks[0], toks[1]
            _, _, feats, extra = self._split(toks[2:], ())
            lemma = extra.get("lemma", word.lower() if tag != "NNP" else word)
            self.add(word, tag, lemma, extra.get("morph", lemma), feats)

    def load_nouns(self, path: Path) -> None:
        for _, toks in self._lines(path):
            lemma = toks[0]
            forms, flags, feats, _ = self._split(toks[1:], NOUN_FORMS)
            self.add(lemma, "NN", lemma, lemma, feats)
            if "nopl" not in flags:
                pl_feats = re.sub(r"\bcount=\S+", "", feats)  # plurals are count nouns
                self.add(forms.get("pl", plural(lemma)), "NNS", lemma, lemma + "+s", pl_feats)

    def load_verbs(self, path: Path) -> None:
        for _, toks in self._lines(path):
            lemma = toks[0]
            forms, flags, feats, _ = self._split(toks[1:], VERB_FORMS)
            dbl = "dbl" in flags
            pst = forms.get("past", past(lemma, dbl))
            self.add(lemma, "VB", lemma, lemma, feats)
            self.add(lemma, "VBP", lemma, lemma, feats)
            self.add(forms.get("3sg", third_sg(lemma)), "VBZ", lemma, lemma + "+s", feats)
            self.add(pst, "VBD", lemma, lemma + "+ed", feats)
            self.add(forms.get("ppart", pst), "VBN", lemma, lemma + "+en", feats)
            self.add(forms.get("ing", ing(lemma, dbl)), "VBG", lemma, lemma + "+ing", feats)

    def load_adjectives(self, path: Path) -> None:
        for _, toks in self._lines(path):
            lemma = toks[0]
            forms, flags, feats, _ = self._split(toks[1:], ADJ_FORMS)
            self.add(lemma, "JJ", lemma, lemma, feats)
            if "grade" in flags or forms:
                dbl = "dbl" in flags
                self.add(forms.get("comp", comparative(lemma, "er", dbl)), "JJR", lemma, lemma + "+er")
                self.add(forms.get("sup", comparative(lemma, "est", dbl)), "JJS", lemma, lemma + "+est")

    @classmethod
    def from_dir(cls, directory: str | Path) -> "Lexicon":
        d = Path(directory)
        lex = cls()
        lex.load_word_list(d / "closed_class.lex")
        lex.load_word_list(d / "adverbs.lex")
        lex.load_word_list(d / "proper_nouns.lex")
        lex.load_nouns(d / "nouns.lex")
        lex.load_verbs(d / "verbs.lex")
        lex.load_adjectives(d / "adjectives.lex")
        return lex

    def write_tsv(self, path: str | Path) -> None:
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["word", "tag", "lemma", "analysis", "features"])
            for e in sorted(self, key=lambda e: (e.word.lower(), e.tag)):
                w.writerow([e.word, e.tag, e.lemma, e.morph, format_feats(e.feats)])
