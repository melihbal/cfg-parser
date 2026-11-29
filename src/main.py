"""Command-line interface.

    python -m src.main "I enjoy historical novels."
    python -m src.main --features --all "Will you attend the meeting tonight?"
    python -m src.main -f tests/sentences.txt
    python -m src.main                       # interactive
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .cky import CKYParser
from .grammar import Grammar
from .lexicon import Lexicon

ROOT_DIR = Path(__file__).resolve().parent.parent
GRAMMAR_PATH = ROOT_DIR / "grammar" / "grammar.fcfg"
LEXICON_DIR = ROOT_DIR / "lexicon"


def load_parser(grammar: Path = GRAMMAR_PATH, lexicon: Path = LEXICON_DIR) -> CKYParser:
    return CKYParser(Grammar.from_file(grammar), Lexicon.from_dir(lexicon))


def report(parser: CKYParser, sentence: str, show_feats: bool, show_all: bool) -> bool:
    result = parser.parse(sentence)
    print(f"> {sentence}")
    if result.unknown:
        print(f"  unknown word(s): {', '.join(result.unknown)}\n")
        return False
    if not result.ok:
        print("  REJECTED (no parse)\n")
        return False
    n = result.count_trees()
    print(f"  ACCEPTED ({n} parse{'s' if n != 1 else ''})")
    trees = result.all_trees() if show_all else [result.best_tree()]
    for t in trees:
        print(t.pretty(feats=show_feats))
    print()
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="CKY parser with feature-based agreement")
    ap.add_argument("sentences", nargs="*", help="sentences to parse")
    ap.add_argument("-f", "--file", help="file with one sentence per line ('#' = comment)")
    ap.add_argument("--features", action="store_true", help="show features on nodes")
    ap.add_argument("--all", action="store_true", help="show all parses, not only the best")
    ap.add_argument("--grammar", default=GRAMMAR_PATH, type=Path)
    ap.add_argument("--lexicon", default=LEXICON_DIR, type=Path)
    args = ap.parse_args(argv)

    parser = load_parser(args.grammar, args.lexicon)
    sentences = list(args.sentences)
    if args.file:
        for line in Path(args.file).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                sentences.append(line.lstrip("* "))
    if sentences:
        for s in sentences:
            report(parser, s, args.features, args.all)
        return 0

    print("Type a sentence (empty line to quit).")
    for line in sys.stdin:
        if not line.strip():
            break
        report(parser, line.strip(), args.features, args.all)
    return 0


if __name__ == "__main__":
    sys.exit(main())
