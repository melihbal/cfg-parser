"""Loading the feature-based CFG and converting it to (extended) CNF.

Grammar file syntax (see ``grammar/grammar.fcfg``)::

    %start ROOT                      start symbol
    @define VH = vform=?vf, tense=?tn  text macro, used as @VH
    LHS[f=v] -> A[f=?x] B|C[g=v1|v2] (D)

* ``?x``          feature variable shared inside one rule
* ``v1|v2``       value set (disjunction) inside a feature
* ``B|C[...]``    category alternatives: one rule per category
* ``(D)``         optional symbol: rules with and without it
* ``{cost=1.5}``  at the end of a rule: cost used to rank ambiguous parses
                  (default 1 per node; the cheapest tree is returned)

Lexical categories (Penn Treebank tags) never occur on a left-hand side.
Words are attached to them through the lexicon.

CNF conversion: rules with more than two right-hand-side symbols are
binarised with hidden symbols (``@<rule>.<k>``). Variables shared across the
split have to survive it, so each hidden symbol carries every variable of the
original rule as a feature (``_x=?x``). Unary rules are kept, and the parser
applies them with a unary closure in each chart cell.
"""

from __future__ import annotations

import itertools
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Tuple

from .features import Pattern, Var, format_feats, parse_feats

_MACRO_DEF = re.compile(r"^@define\s+(\w+)\s*=\s*(.*)$")
_MACRO_USE = re.compile(r"@(\w+)")
_COST = re.compile(r"\{\s*cost\s*=\s*([0-9.]+)\s*\}\s*$")
_SYMBOL = re.compile(r"^([^\[\]]+?)(?:\[(.*)\])?$")


@dataclass(frozen=True)
class Symbol:
    cat: str
    feats: Pattern = field(default_factory=dict, hash=False, compare=False)

    def __str__(self) -> str:
        return f"{self.cat}[{format_feats(self.feats)}]" if self.feats else self.cat


@dataclass
class Rule:
    lhs: Symbol
    rhs: Tuple[Symbol, ...]
    line: int = 0          # line number in the grammar file
    source: str = ""       # original rule text (before expansion)
    cost: float = 1.0      # added to a tree's cost when the rule is used

    def __str__(self) -> str:
        text = f"{self.lhs} -> {' '.join(str(s) for s in self.rhs)}"
        return text if self.cost == 1.0 else f"{text}  {{cost={self.cost:g}}}"

    def variables(self) -> List[str]:
        seen: Dict[str, None] = {}
        for sym in (self.lhs, *self.rhs):
            for value in sym.feats.values():
                if isinstance(value, Var):
                    seen.setdefault(value.name)
        return list(seen)


def _split_symbols(text: str) -> List[str]:
    """Split a rule side on whitespace that is not inside [...]."""
    tokens, depth, current = [], 0, []
    for ch in text:
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
        if ch.isspace() and depth == 0:
            if current:
                tokens.append("".join(current))
                current = []
        else:
            current.append(ch)
    if depth != 0:
        raise ValueError(f"unbalanced brackets in {text!r}")
    if current:
        tokens.append("".join(current))
    return tokens


def _parse_symbol(token: str) -> List[Symbol]:
    """Parse one symbol token; category alternatives give several symbols."""
    m = _SYMBOL.match(token)
    if not m:
        raise ValueError(f"bad symbol {token!r}")
    cats, feat_text = m.group(1), m.group(2)
    feats = parse_feats(feat_text) if feat_text else {}
    return [Symbol(cat.strip(), feats) for cat in cats.split("|") if cat.strip()]


class Grammar:
    def __init__(self, rules: List[Rule], start: str):
        self.start = start
        self.rules = rules
        self.unary: Dict[str, List[Rule]] = {}
        self.binary: Dict[str, List[Rule]] = {}
        for rule in rules:
            if len(rule.rhs) == 1:
                self.unary.setdefault(rule.rhs[0].cat, []).append(rule)
            elif len(rule.rhs) == 2:
                self.binary.setdefault(rule.rhs[0].cat, []).append(rule)
            else:
                raise ValueError(f"rule is not binary/unary: {rule}")

    # ------------------------------------------------------------------ io
    @staticmethod
    def parse_rules(text: str) -> Tuple[List[Rule], str]:
        macros: Dict[str, str] = {}
        rules: List[Rule] = []
        start = "ROOT"

        def expand(s: str, lineno: int) -> str:
            for _ in range(20):
                if "@" not in s:
                    return s
                def sub(m: "re.Match[str]") -> str:
                    if m.group(1) not in macros:
                        raise ValueError(f"line {lineno}: unknown macro @{m.group(1)}")
                    return macros[m.group(1)]
                s = _MACRO_USE.sub(sub, s)
            raise ValueError(f"line {lineno}: macro expansion too deep")

        for lineno, raw in enumerate(text.splitlines(), 1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            if line.startswith("%start"):
                start = line.split()[1]
                continue
            m = _MACRO_DEF.match(line)
            if m:
                macros[m.group(1)] = expand(m.group(2).strip(), lineno)
                continue
            cost = 1.0
            m = _COST.search(line)
            if m:
                cost = float(m.group(1))
                line = line[:m.start()].strip()
            if "->" not in line:
                raise ValueError(f"line {lineno}: expected a rule: {raw!r}")
            left, right = (expand(part, lineno) for part in line.split("->", 1))
            lhs_options = _parse_symbol(left.strip())
            if len(lhs_options) != 1:
                raise ValueError(f"line {lineno}: alternatives not allowed on LHS")
            # each RHS position: list of alternatives, optional ones include None
            positions: List[List[Symbol | None]] = []
            for tok in _split_symbols(right):
                if tok.startswith("(") and tok.endswith(")"):
                    positions.append([None, *_parse_symbol(tok[1:-1])])
                else:
                    positions.append(list(_parse_symbol(tok)))
            for combo in itertools.product(*positions):
                rhs = tuple(s for s in combo if s is not None)
                if rhs:
                    rules.append(Rule(lhs_options[0], rhs, lineno, line, cost))
        return rules, start

    @classmethod
    def from_file(cls, path: str | Path) -> "Grammar":
        rules, start = cls.parse_rules(Path(path).read_text(encoding="utf-8"))
        return cls(to_cnf(rules), start)

    def write(self, path: str | Path) -> None:
        lines = [f"# CNF version: {len(self.rules)} rules "
                 f"({sum(len(v) for v in self.binary.values())} binary, "
                 f"{sum(len(v) for v in self.unary.values())} unary)",
                 f"%start {self.start}", ""]
        lines += [str(r) for r in self.rules]
        Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def to_cnf(rules: List[Rule]) -> List[Rule]:
    """Binarise rules longer than two symbols, passing the variables along."""
    out: List[Rule] = []
    for idx, rule in enumerate(rules):
        if len(rule.rhs) <= 2:
            out.append(rule)
            continue
        carry = {"_" + v: Var(v) for v in rule.variables()}
        rest = list(rule.rhs)
        lhs = rule.lhs
        k = 0
        cost = rule.cost                      # hidden pieces cost nothing
        while len(rest) > 2:
            hidden = Symbol(f"@{idx}.{k}", carry)
            out.append(Rule(lhs, (rest[0], hidden), rule.line, rule.source, cost))
            lhs, rest, k, cost = hidden, rest[1:], k + 1, 0.0
        out.append(Rule(lhs, tuple(rest), rule.line, rule.source, cost))
    return out
