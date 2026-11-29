"""Write the generated resources (e.g. for report appendices).

    python -m src.export

* ``lexicon/full_lexicon.tsv``  every word form with tag, lemma, analysis, features
* ``grammar/grammar_cnf.txt``   the grammar after macro/optional expansion and binarisation
"""

from __future__ import annotations

from collections import Counter

from .grammar import Grammar, to_cnf
from .lexicon import Lexicon
from .main import GRAMMAR_PATH, LEXICON_DIR, ROOT_DIR


def main() -> int:
    lex = Lexicon.from_dir(LEXICON_DIR)
    lex.write_tsv(LEXICON_DIR / "full_lexicon.tsv")
    tags = Counter(e.tag for e in lex)
    print(f"lexicon: {len(lex.entries)} word forms, {len(lex)} entries")
    print("  " + ", ".join(f"{t}={n}" for t, n in sorted(tags.items())))

    rules, start = Grammar.parse_rules(GRAMMAR_PATH.read_text(encoding="utf-8"))
    grammar = Grammar(to_cnf(rules), start)
    grammar.write(ROOT_DIR / "grammar" / "grammar_cnf.txt")
    written = sum(1 for line in GRAMMAR_PATH.read_text().splitlines() if "->" in line.split("#")[0])
    print(f"grammar: {written} rules as written, {len(rules)} after expansion, "
          f"{len(grammar.rules)} in CNF")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
