"""Unit tests:  python -m unittest discover -s tests -v   (from the repository root)"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.cky import tokenize  # noqa: E402
from src.evaluate import parseval, read_sentences  # noqa: E402
from src.features import Var, instantiate, match, parse_feats  # noqa: E402
from src.grammar import Grammar, to_cnf  # noqa: E402
from src.lexicon import Lexicon, past, plural, third_sg, ing  # noqa: E402
from src.main import load_parser  # noqa: E402
from src.tree import read_trees  # noqa: E402

PARSER = load_parser()


class TestFeatures(unittest.TestCase):
    def test_value_sets_intersect(self):
        b = match(parse_feats("agr=?a"), parse_feats("agr=2sg|2pl"), {})
        b = match(parse_feats("agr=?a"), parse_feats("agr=2sg|1sg"), b)
        self.assertEqual(b["a"], frozenset({"2sg"}))

    def test_clash(self):
        b = match(parse_feats("agr=?a"), parse_feats("agr=1sg"), {})
        self.assertIsNone(match(parse_feats("agr=?a"), parse_feats("agr=3sg"), b))
        self.assertIsNone(match(parse_feats("num=sg"), parse_feats("num=pl"), {}))

    def test_missing_feature_is_unconstrained(self):
        self.assertEqual(match(parse_feats("num=sg"), {}, {}), {})

    def test_constrained_variable(self):
        pat = parse_feats("pt=?t:loc|time")
        self.assertIsInstance(pat["pt"], Var)
        b = match(pat, parse_feats("pt=loc|other"), {})
        self.assertEqual(b["t"], frozenset({"loc"}))
        self.assertIsNone(match(pat, parse_feats("pt=other"), {}))

    def test_instantiate(self):
        feats = instantiate(parse_feats("agr=?a, type=decl, x=?unbound"), {"a": frozenset({"3sg"})})
        self.assertEqual(feats, {"agr": frozenset({"3sg"}), "type": frozenset({"decl"})})


class TestGrammar(unittest.TestCase):
    def test_expansion_and_binarisation(self):
        rules, start = Grammar.parse_rules(
            "%start S\n@define F = a=?x\nS -> A|B[@F] (C) D[@F] E\n")
        self.assertEqual(start, "S")
        self.assertEqual(len(rules), 4)            # 2 alternatives x optional C
        cnf = to_cnf(rules)
        self.assertTrue(all(len(r.rhs) <= 2 for r in cnf))
        hidden = [r for r in cnf if r.lhs.cat.startswith("@")]
        self.assertTrue(all("_x" in r.lhs.feats for r in hidden))

    def test_cost(self):
        rules, _ = Grammar.parse_rules("A -> B C {cost=2.5}\n")
        self.assertEqual(rules[0].cost, 2.5)


class TestLexicon(unittest.TestCase):
    def test_spelling_rules(self):
        self.assertEqual(plural("story"), "stories")
        self.assertEqual(plural("box"), "boxes")
        self.assertEqual(third_sg("go"), "goes")
        self.assertEqual(past("stop", dbl=True), "stopped")
        self.assertEqual(past("study"), "studied")
        self.assertEqual(ing("come"), "coming")
        self.assertEqual(ing("lie"), "lying")

    def test_analyses(self):
        lex = PARSER.lexicon
        self.assertIn(("NNS", "friend+s"), {(e.tag, e.morph) for e in lex.lookup("friends")})
        self.assertIn(("VBD", "watch+ed"), {(e.tag, e.morph) for e in lex.lookup("watched")})
        self.assertIn(("VBG", "go+ing"), {(e.tag, e.morph) for e in lex.lookup("going")})
        self.assertIn(("VBD", "go+ed"), {(e.tag, e.morph) for e in lex.lookup("went")})

    def test_tokenizer(self):
        self.assertEqual(tokenize("Don't go."), ["Do", "n't", "go", "."])
        self.assertEqual(tokenize("I cannot swim"), ["I", "can", "not", "swim"])


class TestParser(unittest.TestCase):
    def test_grammatical_sentences_are_accepted(self):
        for s in read_sentences(ROOT / "tests" / "grammatical.txt"):
            with self.subTest(sentence=s):
                self.assertTrue(PARSER.parse(s).ok, s)

    def test_ungrammatical_sentences_are_rejected(self):
        for s in read_sentences(ROOT / "tests" / "ungrammatical.txt"):
            with self.subTest(sentence=s):
                self.assertFalse(PARSER.parse(s).ok, s)

    def test_parseval(self):
        m = parseval(PARSER, read_trees(str(ROOT / "tests" / "gold.mrg")))
        self.assertGreaterEqual(m["f1"], 0.9)


if __name__ == "__main__":
    unittest.main()
