"""CKY parser with feature unification.

This is an ordinary bottom-up CKY parser over the binarised grammar, with
two extensions:

1. **Features.** Every chart entry is a category plus a feature bundle. A rule
   ``A -> B C`` applies to entries B and C only if their features unify with
   the rule's patterns. The resulting A gets the features that the shared
   variables carry up. Two entries with the same category and features in the
   same cell are merged, so the chart stays a packed forest.
2. **Unary rules.** After a cell is filled, unary rules are applied until no
   new entry appears (unary closure).

Agreement violations therefore stop the offending constituents from being
built at all, and an ill-formed sentence gets no ROOT entry.

When a sentence is ambiguous, ``best_tree`` returns the cheapest derivation:
every node costs 1 unless its rule says otherwise (``{cost=..}`` in the
grammar), so by default the tree with the fewest nodes wins (ties: first
derivation found). ``count_trees`` returns the
number of distinct trees.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from typing import Dict, List, Optional, Tuple, Union

from .features import Feats, freeze, instantiate, match
from .grammar import Grammar, Rule
from .lexicon import LexEntry, Lexicon
from .tree import Tree

INF = float("inf")


@dataclass(eq=False)
class Entry:
    cat: str
    feats: Feats
    start: int
    end: int
    # each derivation is a LexEntry (word) or (rule, child entries)
    derivs: List[Union[LexEntry, Tuple[Rule, Tuple["Entry", ...]]]] = field(default_factory=list)

    def __repr__(self) -> str:
        return f"<{self.cat} {self.start}-{self.end}>"


class Chart:
    def __init__(self, n: int):
        self.n = n
        self._cells: Dict[Tuple[int, int], Dict[tuple, Entry]] = {}
        self._by_cat: Dict[Tuple[int, int], Dict[str, List[Entry]]] = {}

    def add(self, i: int, j: int, cat: str, feats: Feats, deriv) -> Tuple[Entry, bool]:
        cell = self._cells.setdefault((i, j), {})
        key = (cat, freeze(feats))
        entry = cell.get(key)
        if entry is not None:
            entry.derivs.append(deriv)
            return entry, False
        entry = Entry(cat, feats, i, j, [deriv])
        cell[key] = entry
        self._by_cat.setdefault((i, j), {}).setdefault(cat, []).append(entry)
        return entry, True

    def by_cat(self, i: int, j: int) -> Dict[str, List[Entry]]:
        return self._by_cat.get((i, j), {})

    def entries(self, i: int, j: int) -> List[Entry]:
        return list(self._cells.get((i, j), {}).values())

    def size(self) -> int:
        return sum(len(c) for c in self._cells.values())


@dataclass
class ParseResult:
    tokens: List[str]
    chart: Optional[Chart]
    roots: List[Entry]
    unknown: List[str]

    @property
    def ok(self) -> bool:
        return bool(self.roots)

    def best_tree(self) -> Optional[Tree]:
        if not self.roots:
            return None
        memo: Dict[int, Tuple[float, object]] = {}
        best = min(self.roots, key=lambda e: _best(e, memo, set())[0])
        return _build(best, memo)

    def count_trees(self) -> int:
        memo: Dict[int, int] = {}
        return sum(_count(r, memo, set()) for r in self.roots)

    def all_trees(self, limit: int = 50) -> List[Tree]:
        trees: List[Tree] = []
        for r in self.roots:
            for t in _enumerate(r, set()):
                trees.append(t)
                if len(trees) >= limit:
                    return trees
        return trees


# ---------------------------------------------------------- forest helpers
def _best(e: Entry, memo, active) -> Tuple[float, object]:
    if id(e) in memo:
        return memo[id(e)]
    if id(e) in active:          # unary cycle
        return INF, None
    active.add(id(e))
    best: Tuple[float, object] = (INF, None)
    for d in e.derivs:
        if isinstance(d, LexEntry):
            cost = 1.0
        else:
            cost = d[0].cost + sum(_best(c, memo, active)[0] for c in d[1])
        if cost < best[0]:
            best = (cost, d)
    active.discard(id(e))
    memo[id(e)] = best
    return best


def _build(e: Entry, memo) -> Tree:
    d = memo[id(e)][1]
    return _make(e, d, lambda c: _build(c, memo))


def _make(e: Entry, d, child_tree) -> Tree:
    if isinstance(d, LexEntry):
        return Tree(e.cat, [d.word], e.feats)
    children: List[Union[Tree, str]] = []
    for c in d[1]:
        t = child_tree(c)
        if c.cat.startswith("@"):        # hidden binarisation node: splice
            children.extend(t.children)
        else:
            children.append(t)
    return Tree(e.cat, children, e.feats)


def _count(e: Entry, memo, active) -> int:
    if id(e) in memo:
        return memo[id(e)]
    if id(e) in active:
        return 0
    active.add(id(e))
    total = 0
    for d in e.derivs:
        if isinstance(d, LexEntry):
            total += 1
        else:
            prod = 1
            for c in d[1]:
                prod *= _count(c, memo, active)
            total += prod
    active.discard(id(e))
    memo[id(e)] = total
    return total


def _enumerate(e: Entry, active):
    if id(e) in active:
        return
    active = active | {id(e)}
    for d in e.derivs:
        if isinstance(d, LexEntry):
            yield _make(e, d, None)
            continue
        kids = d[1]
        if len(kids) == 1:
            for a in _enumerate(kids[0], active):
                yield _make(e, d, _const({id(kids[0]): a}))
        else:
            for a in _enumerate(kids[0], active):
                for b in _enumerate(kids[1], active):
                    yield _make(e, d, _const({id(kids[0]): a, id(kids[1]): b}))


def _const(trees):
    return lambda c: trees[id(c)]


# -------------------------------------------------------------- tokenizer
_TOKEN = re.compile(r"n't|'s|'re|'m|'ll|'ve|'d|\w+(?=n't)|\w+|[^\w\s]")


def tokenize(sentence: str) -> List[str]:
    """Penn Treebank style tokenisation (``don't`` -> ``do n't``, ``cannot`` -> ``can not``)."""
    tokens: List[str] = []
    for tok in _TOKEN.findall(sentence):
        if tok.lower() == "cannot":
            tokens += [tok[:3], tok[3:]]
        else:
            tokens.append(tok)
    return tokens


# ------------------------------------------------------------------ parser
class CKYParser:
    def __init__(self, grammar: Grammar, lexicon: Lexicon):
        self.grammar = grammar
        self.lexicon = lexicon

    def parse(self, sentence: Union[str, List[str]]) -> ParseResult:
        tokens = tokenize(sentence) if isinstance(sentence, str) else list(sentence)
        unknown = [t for t in tokens if t not in self.lexicon]
        if unknown or not tokens:
            return ParseResult(tokens, None, [], unknown)

        n = len(tokens)
        chart = Chart(n)
        for i, tok in enumerate(tokens):
            new = []
            for le in self.lexicon.lookup(tok):
                le = replace(le, word=tok)       # keep the original spelling in the tree
                entry, is_new = chart.add(i, i + 1, le.tag, le.feats, le)
                if is_new:
                    new.append(entry)
            self._unary_closure(chart, i, i + 1, new)

        for length in range(2, n + 1):
            for i in range(n - length + 1):
                j = i + length
                new = []
                for k in range(i + 1, j):
                    self._combine(chart, i, k, j, new)
                self._unary_closure(chart, i, j, new)

        roots = [e for e in chart.entries(0, n) if e.cat == self.grammar.start]
        return ParseResult(tokens, chart, roots, [])

    def _combine(self, chart: Chart, i: int, k: int, j: int, new: List[Entry]) -> None:
        right = chart.by_cat(k, j)
        if not right:
            return
        for lcat, lefts in chart.by_cat(i, k).items():
            for rule in self.grammar.binary.get(lcat, ()):
                rights = right.get(rule.rhs[1].cat)
                if not rights:
                    continue
                p_left, p_right = rule.rhs[0].feats, rule.rhs[1].feats
                for b in lefts:
                    bind = match(p_left, b.feats, {})
                    if bind is None:
                        continue
                    for c in rights:
                        bind2 = match(p_right, c.feats, bind)
                        if bind2 is None:
                            continue
                        feats = instantiate(rule.lhs.feats, bind2)
                        entry, is_new = chart.add(i, j, rule.lhs.cat, feats, (rule, (b, c)))
                        if is_new:
                            new.append(entry)

    def _unary_closure(self, chart: Chart, i: int, j: int, agenda: List[Entry]) -> None:
        while agenda:
            child = agenda.pop()
            for rule in self.grammar.unary.get(child.cat, ()):
                bind = match(rule.rhs[0].feats, child.feats, {})
                if bind is None:
                    continue
                feats = instantiate(rule.lhs.feats, bind)
                entry, is_new = chart.add(i, j, rule.lhs.cat, feats, (rule, (child,)))
                if is_new:
                    agenda.append(entry)
