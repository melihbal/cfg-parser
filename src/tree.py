"""Parse trees in Penn Treebank bracket notation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Union

from .features import Feats, format_feats


@dataclass
class Tree:
    label: str
    children: List[Union["Tree", str]] = field(default_factory=list)
    feats: Optional[Feats] = None

    # ------------------------------------------------------------ access
    def is_preterminal(self) -> bool:
        return len(self.children) == 1 and isinstance(self.children[0], str)

    def leaves(self) -> List[str]:
        out: List[str] = []
        for c in self.children:
            out.extend([c] if isinstance(c, str) else c.leaves())
        return out

    def pos(self) -> List[Tuple[str, str]]:
        if self.is_preterminal():
            return [(self.children[0], self.label)]  # type: ignore[list-item]
        out: List[Tuple[str, str]] = []
        for c in self.children:
            if isinstance(c, Tree):
                out.extend(c.pos())
        return out

    def size(self) -> int:
        return 1 + sum(c.size() for c in self.children if isinstance(c, Tree))

    def constituents(self, start: int = 0) -> List[Tuple[str, int, int]]:
        """Labelled spans (label, start, end) of all phrasal nodes."""
        spans: List[Tuple[str, int, int]] = []
        self._spans(start, spans)
        return spans

    def _spans(self, start: int, out: list) -> int:
        if self.is_preterminal():
            return start + 1
        pos = start
        for c in self.children:
            pos = c._spans(pos, out) if isinstance(c, Tree) else pos + 1
        out.append((self.label, start, pos))
        return pos

    # ------------------------------------------------------------ output
    def to_bracket(self, feats: bool = False) -> str:
        label = self._label(feats)
        if self.is_preterminal():
            return f"({label} {self.children[0]})"
        inner = " ".join(c if isinstance(c, str) else c.to_bracket(feats) for c in self.children)
        return f"({label} {inner})"

    def pretty(self, feats: bool = False, indent: int = 0) -> str:
        pad = "  " * indent
        if self.is_preterminal():
            return f"{pad}({self._label(feats)} {self.children[0]})"
        if all(isinstance(c, Tree) and c.is_preterminal() for c in self.children):
            return pad + self.to_bracket(feats)
        lines = [f"{pad}({self._label(feats)}"]
        for c in self.children:
            lines.append(c.pretty(feats, indent + 1) if isinstance(c, Tree) else pad + "  " + c)
        lines[-1] += ")"
        return "\n".join(lines)

    def _label(self, feats: bool) -> str:
        if feats and self.feats:
            return f"{self.label}[{format_feats(self.feats).replace(' ', '')}]"
        return self.label

    def __str__(self) -> str:
        return self.to_bracket()

    # ------------------------------------------------------------- input
    @classmethod
    def from_bracket(cls, text: str) -> "Tree":
        tokens = text.replace("(", " ( ").replace(")", " ) ").split()
        pos = 0

        def parse() -> Tree:
            nonlocal pos
            if tokens[pos] != "(":
                raise ValueError(f"expected '(' at token {pos}: {tokens[pos]!r}")
            pos += 1
            node = cls(tokens[pos])
            pos += 1
            while tokens[pos] != ")":
                if tokens[pos] == "(":
                    node.children.append(parse())
                else:
                    node.children.append(tokens[pos])
                    pos += 1
            pos += 1
            return node

        tree = parse()
        if pos != len(tokens):
            raise ValueError("trailing tokens after tree")
        return tree


def read_trees(path: str) -> List[Tree]:
    """Read trees separated by blank lines; '#' starts a comment line."""
    trees, buf = [], []
    with open(path, encoding="utf-8") as f:
        for line in list(f) + [""]:
            if line.lstrip().startswith("#"):
                continue
            if line.strip():
                buf.append(line.strip())
            elif buf:
                trees.append(Tree.from_bracket(" ".join(buf)))
                buf = []
    return trees
