# CMPE 561 – Application Project 2: CFG + CKY Parser for English

A context-free grammar and a CKY parser, written from scratch, for simple English sentences in SVO order
(declarative, imperative and question forms). The parser checks agreement using morphological features.

## Layout

| Path | Contents |
|---|---|
| `grammar/` | CFG rules (original and CNF) |
| `lexicon/` | Lexicon with Penn Treebank tags and morphological analyses |
| `agreement/` | Design of the agreement constraints (features, unification rules) |
| `src/` | CKY parser and supporting code |
| `tests/` | Test sentences (grammatical and ungrammatical) and evaluation |
| `docs/` | Progress report and system paper |

## Milestones

- [ ] **Progress report: 01.12.2026 23:59 (e-mail).** Grammar, lexicon and agreement design complete.
- [ ] **Final submission: 15.12.2026 23:59 (Moodle).** Code (zip), system paper (pdf), work-sharing document (pdf).
