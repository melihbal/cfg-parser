"""Evaluation of the parser.

1. PARSEVAL against hand-annotated gold trees (``tests/gold.mrg``):
   labelled precision, recall and F1 over constituents, average crossing
   brackets, exact match and POS-tag accuracy. Following evalb, the
   preterminal (POS) level and the ROOT node are not counted as constituents.
2. Grammaticality judgements: the share of well-formed sentences accepted
   (``tests/grammatical.txt``) and ill-formed sentences rejected
   (``tests/ungrammatical.txt``).
3. The same on the held-out sets (``tests/heldout_*.txt``, written by another
   LLM without access to the grammar). Sentences with out-of-vocabulary words
   are counted separately.

    python -m src.evaluate [-v]
"""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import List, Tuple

from .main import ROOT_DIR, load_parser
from .tree import Tree, read_trees

TESTS = ROOT_DIR / "tests"


def brackets(tree: Tree) -> Counter:
    return Counter(c for c in tree.constituents() if c[0] != "ROOT")


def crossing(test: Counter, gold: Counter) -> int:
    gold_spans = {(s, e) for _, s, e in gold}
    return sum(n for (_, s, e), n in test.items()
               if any(gs < s < ge < e or s < gs < e < ge for gs, ge in gold_spans))


def parseval(parser, gold_trees: List[Tree], verbose: bool = False) -> dict:
    tot = Counter()
    for i, gold in enumerate(gold_trees, 1):
        tokens = gold.leaves()
        result = parser.parse(tokens)
        test = result.best_tree()
        g = brackets(gold)
        tot["sentences"] += 1
        tot["gold"] += sum(g.values())
        tot["tags_total"] += len(tokens)
        if test is None:
            tot["failed"] += 1
            if verbose:
                print(f"[{i:2}] NO PARSE  {' '.join(tokens)}")
            continue
        t = brackets(test)
        match = sum((g & t).values())
        tot["test"] += sum(t.values())
        tot["match"] += match
        tot["crossing"] += crossing(t, g)
        tot["exact"] += int(g == t)
        tot["tags_correct"] += sum(a == b for a, b in zip(gold.pos(), test.pos()))
        if verbose:
            p = match / max(sum(t.values()), 1)
            r = match / max(sum(g.values()), 1)
            flag = "EXACT" if g == t else f"P={p:.2f} R={r:.2f}"
            print(f"[{i:2}] {flag:<14} {' '.join(tokens)}")
            if g != t:
                for lab, s, e in sorted((t - g).elements(), key=lambda x: (x[1], -x[2])):
                    print(f"       + {lab} {' '.join(tokens[s:e])}   (not in gold)")
                for lab, s, e in sorted((g - t).elements(), key=lambda x: (x[1], -x[2])):
                    print(f"       - {lab} {' '.join(tokens[s:e])}   (missed)")
    p = tot["match"] / tot["test"] if tot["test"] else 0.0
    r = tot["match"] / tot["gold"] if tot["gold"] else 0.0
    return {
        "sentences": tot["sentences"],
        "parsed": tot["sentences"] - tot["failed"],
        "precision": p,
        "recall": r,
        "f1": 2 * p * r / (p + r) if p + r else 0.0,
        "exact_match": tot["exact"] / tot["sentences"],
        "avg_crossing": tot["crossing"] / max(tot["sentences"] - tot["failed"], 1),
        "tag_accuracy": tot["tags_correct"] / tot["tags_total"],
    }


def read_sentences(path: Path) -> List[str]:
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.lstrip().startswith("#")]


def judgements(parser, verbose: bool = False) -> Tuple[int, int, int, int]:
    good = read_sentences(TESTS / "grammatical.txt")
    bad = read_sentences(TESTS / "ungrammatical.txt")
    accepted = 0
    for s in good:
        ok = parser.parse(s).ok
        accepted += ok
        if verbose and not ok:
            print(f"  wrongly rejected: {s}")
    rejected = 0
    for s in bad:
        ok = parser.parse(s).ok
        rejected += not ok
        if verbose and ok:
            print(f"  wrongly accepted: *{s}")
    return accepted, len(good), rejected, len(bad)


def heldout(parser, verbose: bool = False) -> None:
    sets = [(f"{prefix}_grammatical.txt", True) for prefix in ("heldout", "heldout2")]
    sets += [(f"{prefix}_ungrammatical.txt", False) for prefix in ("heldout", "heldout2")]
    for name, want_ok in sorted(sets):
        path = TESTS / name
        if not path.exists():
            continue
        correct = in_vocab = oov = 0
        for s in read_sentences(path):
            result = parser.parse(s)
            if result.unknown:
                oov += 1
                continue
            in_vocab += 1
            if result.ok == want_ok:
                correct += 1
            elif verbose:
                print(f"  wrong: {'' if want_ok else '*'}{s}")
        verb = "accepted" if want_ok else "rejected"
        print(f"  {name:<26} {verb} {correct}/{in_vocab} in-vocabulary "
              f"({correct / max(in_vocab, 1):.2%}); {oov} out-of-vocabulary")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-v", "--verbose", action="store_true", help="per-sentence details")
    ap.add_argument("--gold", default=TESTS / "gold.mrg", type=Path)
    args = ap.parse_args(argv)

    parser = load_parser()
    print("PARSEVAL on", args.gold.relative_to(ROOT_DIR) if args.gold.is_relative_to(ROOT_DIR) else args.gold)
    m = parseval(parser, read_trees(str(args.gold)), args.verbose)
    print(f"  sentences parsed     {m['parsed']}/{m['sentences']}")
    print(f"  labelled precision   {m['precision']:.2%}")
    print(f"  labelled recall      {m['recall']:.2%}")
    print(f"  labelled F1          {m['f1']:.2%}")
    print(f"  exact match          {m['exact_match']:.2%}")
    print(f"  avg crossing brackets {m['avg_crossing']:.2f}")
    print(f"  POS tag accuracy     {m['tag_accuracy']:.2%}")

    print("\nGrammaticality judgements")
    acc, n_good, rej, n_bad = judgements(parser, args.verbose)
    print(f"  well-formed accepted {acc}/{n_good} ({acc / n_good:.2%})")
    print(f"  ill-formed rejected  {rej}/{n_bad} ({rej / n_bad:.2%})")
    print(f"  overall accuracy     {(acc + rej) / (n_good + n_bad):.2%}")

    print("\nHeld-out judgements (see tests/heldout_results.md)")
    heldout(parser, args.verbose)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
