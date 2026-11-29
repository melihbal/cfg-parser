# CMPE 561 – Application Project 2: CFG + CKY Parser for English

A feature-based context-free grammar and a CKY parser, written from scratch in Python
(standard library only), for simple English sentences in SVO order. It covers
declaratives, imperatives, yes/no questions and wh-questions, and uses feature
unification during parsing to reject sentences with agreement violations.

```bash
python3 -m src.main "Will you attend the meeting tonight?"
```
```
> Will you attend the meeting tonight?
  ACCEPTED (1 parse)
(ROOT
  (SQ
    (MD Will)
    (NP (PRP you))
    (VP
      (VP
        (VB attend)
        (NP
          (DT the)
          (NOM (NN meeting))))
      (NP-TMP (NN tonight))))
  (. ?))
```
```bash
python3 -m src.main "I will help my father yesterday."
```
```
> I will help my father yesterday.
  REJECTED (no parse)
```

## Usage

Requires Python 3.9+, with no third-party packages. Run these from the repository root.

| Command | What it does |
|---|---|
| `python3 -m src.main "sentence"` | parse one or more sentences |
| `python3 -m src.main --features --all "sentence"` | show feature bundles and every parse |
| `python3 -m src.main -f tests/grammatical.txt` | parse a file (one sentence per line) |
| `python3 -m src.main` | interactive mode |
| `python3 -m src.evaluate [-v]` | PARSEVAL on the gold trees + accept/reject accuracy |
| `python3 -m unittest discover -s tests -v` | unit tests |
| `python3 -m src.export` | regenerate `lexicon/full_lexicon.tsv` and `grammar/grammar_cnf.txt` |

## Repository layout

| Path | Contents |
|---|---|
| `grammar/grammar.fcfg` | **the grammar**: feature-annotated CFG rules, with comments |
| `grammar/grammar_cnf.txt` | generated: the grammar after expansion and CNF binarisation |
| `lexicon/*.lex` | **the lexicon** sources (Penn Treebank tags, morphological features) |
| `lexicon/full_lexicon.tsv` | generated: every word form with tag, lemma, analysis and features |
| `agreement/README.md` | **agreement design**: features, rules and examples |
| `src/features.py` | feature value sets and unification |
| `src/grammar.py` | grammar loader (macros, alternatives, optional symbols) and CNF conversion |
| `src/lexicon.py` | lexicon loader + simulated morphological analyser |
| `src/cky.py` | CKY parser with unification, unary closure and parse ranking |
| `src/tree.py` | parse trees (bracket notation) |
| `src/evaluate.py` | PARSEVAL metrics and grammaticality-judgement accuracy |
| `tests/grammatical.txt`, `tests/ungrammatical.txt` | test sentences (accept / reject) |
| `tests/gold.mrg` | hand-annotated gold trees |
| `docs/` | progress report and system paper |

## Design in brief

- **Grammar.** 98 hand-written rules with Penn Treebank labels (S, SQ, SBARQ, NP,
  VP, PP, ADJP, ADVP, WHNP, WHADVP, NP-TMP), plus NOM for the nominal (N-bar) level.
  Macros, category alternatives (`VBZ|VBP`) and optional symbols (`(RB)`) expand to
  257 rules, and binarisation gives 344 rules.
- **CNF.** Long rules are binarised with hidden symbols that carry all of the rule's
  feature variables, so agreement across the split is preserved. Unary rules are
  kept and handled by a unary closure in each chart cell.
- **Lexicon.** 1281 word forms / 1545 entries. Closed classes are listed nearly in
  full. Open-class lemmas are inflected by spelling rules, and irregular forms are
  listed. Each entry has the analysis the parser would get from a morphological
  analyser (e.g. `friends → friend+s`, `went → go+ed`) and a feature bundle.
- **Agreement.** Features with value sets, unified during CKY. See
  [agreement/README.md](agreement/README.md).
- **Ambiguity.** The chart is a packed forest. The parser returns the cheapest tree:
  each node costs 1, and rules may carry a cost (used to prefer VP- over
  NP-attachment of PPs).

## Current results

| Test | Result |
|---|---|
| PARSEVAL, 20 gold trees | labelled P/R/F1 = 100%, exact match 100%, tagging 100% |
| Well-formed sentences accepted | 96/96 |
| Ill-formed sentences rejected | 56/56 |

| Held-out set 1, first run (100 sentences by another LLM, 80 in vocabulary) | 69/80 = 86.3% |
| Held-out set 2, first run (110 sentences, 79 in vocabulary) | 72/79 = 91.1% |

The main test sets were written together with the grammar, so they show coverage rather
than performance on unseen text. The held-out sets were written by a different LLM without
access to the grammar, and their first runs are the honest scores. Both have since been used to
fix the grammar (see [tests/heldout_results.md](tests/heldout_results.md)), so a fresh
set is needed for the final evaluation.

## Milestones

- [x] Grammar rules designed
- [x] Lexicon built
- [x] Agreement design
- [ ] **Progress report: 01.12.2026 23:59 (e-mail)**
- [ ] More testing, held-out evaluation set
- [ ] **Final submission: 15.12.2026 23:59 (Moodle)**: code (zip), system paper (pdf), work-sharing document (pdf)
