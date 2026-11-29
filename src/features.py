"""Feature bundles and unification used for agreement checking.

A *feature bundle* maps feature names to value sets (frozensets of atomic
values), e.g. ``{"agr": {"3sg"}, "case": {"nom", "acc"}}``.

* A value set lists the values a constituent is still compatible with, so
  "you" is ``agr=2sg|2pl`` and "the" is ``num=sg|pl``.
* A feature that is missing from a bundle is unconstrained (any value).
* Unifying two value sets is set intersection. An empty intersection is a
  clash, and the rule application fails.

Grammar rules attach feature *patterns* to their symbols. A pattern value is
either a constant value set or a variable (written ``?x``). A variable used on
several symbols of the same rule forces those constituents to agree, and its
value is copied to the left-hand side (feature percolation).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, FrozenSet, Optional, Union


@dataclass(frozen=True)
class Var:
    """A feature variable in a rule pattern.

    ``?name`` is a plain variable. ``?name:v1|v2`` is a variable whose value
    must also lie in ``{v1, v2}``.
    """

    name: str
    values: Optional[FrozenSet[str]] = None

    def __repr__(self) -> str:
        if self.values is None:
            return "?" + self.name
        return f"?{self.name}:{'|'.join(sorted(self.values))}"


Value = FrozenSet[str]
PatternValue = Union[Value, Var]
Feats = Dict[str, Value]
Pattern = Dict[str, PatternValue]
Bindings = Dict[str, Optional[Value]]

_ITEM_SPLIT = re.compile(r"[,\s]+")


def parse_value(text: str) -> PatternValue:
    text = text.strip()
    if not text:
        raise ValueError("empty feature value")
    if text.startswith("?"):
        name, _, constraint = text[1:].partition(":")
        return Var(name, _value_set(constraint) if constraint else None)
    return _value_set(text)


def _value_set(text: str) -> Value:
    return frozenset(v.strip() for v in text.split("|") if v.strip())


def parse_feats(text: str) -> Pattern:
    """Parse ``"num=sg|pl, agr=?a"`` (commas and/or spaces separate items)."""
    feats: Pattern = {}
    for item in _ITEM_SPLIT.split(text.strip()):
        if not item:
            continue
        if "=" not in item:
            raise ValueError(f"bad feature item {item!r} (expected name=value)")
        name, value = item.split("=", 1)
        feats[name.strip()] = parse_value(value)
    return feats


def meet(a: Optional[Value], b: Optional[Value]) -> Optional[Value]:
    """Intersection where ``None`` stands for 'unconstrained'."""
    if a is None:
        return b
    if b is None:
        return a
    return a & b


def match(pattern: Pattern, feats: Feats, bindings: Bindings) -> Optional[Bindings]:
    """Unify a rule pattern with a constituent's features.

    Returns the extended variable bindings, or ``None`` on a feature clash.
    ``bindings`` is not modified.
    """
    result: Optional[Bindings] = None
    for name, pval in pattern.items():
        fval = feats.get(name)
        if isinstance(pval, Var):
            current = (result if result is not None else bindings).get(pval.name)
            new = meet(current, fval)
            if pval.values is not None:
                new = meet(new, pval.values)
            if new is not None and not new:
                return None
            if new is not current:
                if result is None:
                    result = dict(bindings)
                result[pval.name] = new
        elif fval is not None and not (pval & fval):
            return None
    return result if result is not None else bindings


def instantiate(pattern: Pattern, bindings: Bindings) -> Feats:
    """Build the feature bundle of a rule's left-hand side."""
    feats: Feats = {}
    for name, pval in pattern.items():
        if isinstance(pval, Var):
            value = bindings.get(pval.name, None)
            if value is None:
                value = pval.values
            if value is not None:
                feats[name] = value
        else:
            feats[name] = pval
    return feats


def freeze(feats: Feats) -> tuple:
    """Hashable, order-independent representation of a feature bundle."""
    return tuple(sorted((k, tuple(sorted(v))) for k, v in feats.items()))


def format_value(value: PatternValue) -> str:
    if isinstance(value, Var):
        return repr(value)
    return "|".join(sorted(value))


def format_feats(feats: Pattern) -> str:
    return ", ".join(f"{k}={format_value(v)}" for k, v in sorted(feats.items()))
