# Agreement design

Agreement is handled with **feature unification inside CKY**. Every chart entry is a
category plus a feature bundle. A rule applies only if the features of its children
unify with the rule's patterns, so a constituent that violates agreement is never
built. An ill-formed sentence therefore never gets a `ROOT` entry.

## Mechanism

| Concept | Representation | Example |
|---|---|---|
| Feature value | a **set** of still-possible atomic values | `you` → `agr=2sg\|2pl` |
| Missing feature | unconstrained (any value) | `the` has no `agr` |
| Unification | set **intersection**; empty = clash | `{2sg,2pl} ∩ {1sg,2sg,1pl,2pl,3pl} = {2sg,2pl}` |
| Shared variable `?x` | forces two constituents to agree, and percolates the value to the parent | `S -> NP[agr=?a] VP[agr=?a]` |
| Constrained variable `?x:v1\|v2` | variable that must also lie in {v1, v2} | `PP[pt=?t:loc\|time]` |

Using value sets keeps ambiguous words in a single entry and avoids multiplying
lexical entries. For example, `the` (`num=sg|pl`) and the bare verb `enjoy` (`VBP`,
`agr=1sg|2sg|1pl|2pl|3pl`) each have one entry.

**Where features come from.** The morphological analysis of each word (simulated by
`src/lexicon.py`, as allowed by the project description) gives a Penn Treebank tag,
a lemma, an analysis such as `watch+ed`, and a feature bundle. Features that depend
only on the tag (e.g. every `VBZ` is `vform=fin tense=pres agr=3sg`) are filled in
from per-tag defaults. Lexical features (subcategorisation, count/mass, noun
semantics) come from the lexicon files.

To prevent accidental matches, every feature that a rule checks on a lexical category
has a default for that tag. For example, all verbs get `subcat=none pcomp=none` unless
the lexicon says otherwise.

## Agreement phenomena

| # | Phenomenon | Features | Rule(s) (simplified) | Rejected example |
|---|---|---|---|---|
| 1 | Subject–verb (person, number) | `agr` | `S -> NP[case=nom, agr=?a] VP[vform=fin, agr=?a]` | \*I buys a gift. / \*They was happy. |
| 2 | Determiner–noun number | `num` | `NP -> DT[num=?n, count=?k] NOM[num=?n, count=?k]` | \*I read a historical novels. / \*These book is … |
| 2b | a / an | `init` | `NP -> DT[init=?i] NOM[init=?i]`; `init` (v/c) is the first sound of a word, carried up from the leftmost word of NOM/ADJP | \*She read a interesting book. / \*an university |
| 2c | Quantifier–noun number/count | `num`, `count`, `quant` | `NOM -> ADJP[num=?n, count=?k] NOM[num=?n, count=?k]` (many = pl count, much = sg mass) | \*I have many money. |
| 3 | Count vs. mass nouns | `count` | bare NP only for plural or mass: `NP -> NOM[num=pl]`, `NP -> NOM[num=sg, count=mass]`; `a` is `count=count` | \*I bought present. / \*A music is loud. |
| 4 | Pronoun case | `case` | subject `NP[case=nom]`, object / prepositional object `NP[case=acc]` | \*Me bought a present. / \*I helped she. |
| 5 | Tense vs. time adverbials | `tense` | adjuncts share the VP's tense: `VP[tense=?t] -> VP[tense=?t] NP-TMP[tense=?t]`; auxiliaries pass their tense down: `VP -> MD[tense=?t] VP[vform=base, tense=?t]` | \*I will help my father yesterday. / \*We have visited Istanbul yesterday. |
| 6 | Verb form selected by auxiliaries | `vform`, `aux` | modal/do + `base`, have + `en`, be + `ing`, be + `pass` | \*I am go … / \*He has went … / \*Did you came …? |
| 6b | Auxiliary order (modal < perfect < progressive < passive) | `ord` | each auxiliary VP records its position; e.g. progressive `VP[ord=prog] -> be VP[vform=ing, ord=pass\|main]` | \*I am having read the book. / \*She is being going. |
| 7 | Subcategorisation (complements) | `subcat` | one VP rule per frame: `intr`, `np`, `np_np`, `pp`, `np_pp`, `pp_pp` (from…to…), `vpto` (to-infinitive) | \*I went the school. / \*I enjoy to read. / \*He put the book. |
| 8 | Preposition selected by the verb | `pcomp`, `pf` | `VP -> V[subcat=pp, pcomp=?p] PP[pf=?p]` | \*She listens music. / \*I went at the school. |
| 9 | Passive needs a missing object | `gap` | `VP[vform=pass] -> VP[vform=en, gap=np]` | \*I was read the book. |
| 10 | Motion verbs vs. location PPs | `mot`, `pt`, `sem` | location PPs only modify `mot=no` VPs; a PP's type is `pt(preposition) ∩ sem(noun)` | \*I went in the school. |
| 11 | Imperatives have no past reference | `tense` | `S[imp] -> VP[vform=base, tense=pres\|fut]` | \*Listen to the music yesterday. |
| 12 | Existential *there* | `agr` | verb agrees with the NP after it | \*There is books … / \*There are a book … |
| 13 | Coordination | `agr`, `vform`, `tense` | `X and Y` is `agr=3pl`; coordinated VPs share form and tense | \*I went to the market and buy apples. |
| 13b | Double negation | `neg` | *never* marks its VP `neg=yes`; `not` only combines with `VP[neg=no]` | \*She does not never visit the museum. |
| 14 | Sentence type vs. punctuation | `ptype` | `ROOT -> S[decl\|imp] .[decl]`, `ROOT -> SQ .[q]` | \*Will you attend the meeting. |

### Notes on the trickier cases

**Tense (5).** A time adverbial attaches to the lowest main-verb VP. At that point a
bare VP such as *help my father yesterday* has no tense of its own, so the adverbial
gives it `tense=past`. The modal then requires its complement to share its own tense
(`will` = `fut`), and `{past} ∩ {fut} = ∅` blocks the parse. Adverbial tense values
are value sets: `already`/`recently`/`lately` = past|pres|perf, `yesterday` = past, `tonight`/`tomorrow` = pres|fut (*I am leaving
tomorrow*), `today` = unconstrained, `last` = past, `next` = pres|fut. The present
perfect (*have*, *has*) gets its own value `perf`. It is compatible with *already*,
*recently*, *now*, *today* and *tonight*, but not with *yesterday* (past only) or
*tomorrow*, so *\*We have visited Istanbul yesterday* and *\*She has arrived tomorrow*
are both rejected, as in English.

**Passive (9).** The participle VP of a transitive verb can be built with its object
missing (`gap=np`), and only such a VP can become a passive VP. *read the book* has
no gap, so *\*I was read the book* fails. The same `gap` feature drives object
wh-questions: `SBARQ -> WHNP SQ[gap=np]` (*What did you buy?*). *read* is listed
without a double-object frame. Otherwise *I was read the book* would be the
(grammatical) passive of *someone read me the book*.

**Location vs. direction (10).** Prepositions list the PP types they can form
(`in` = loc|time, `to` = dir, `with` = other). Nouns list the types they are
compatible with (`school` = loc|dir, `morning` = time; `other/of/cmp` are always
allowed). The PP's type is the intersection, so *in the school* is `loc` and
*in the morning* is `time`. *go* takes only a `to/into/toward(s)` PP complement and
is `mot=yes`, so the only remaining analysis of *in the school* (a location adjunct)
is blocked. *I went to school in the morning* is still fine, and so is *I walked in
the park* (*walk* is not `mot=yes`).

**Auxiliary order (6b).** Following the order on the course slides (modal – perfect –
progressive – passive), every VP carries `ord`: `mod`, `perf`, `prog`, `pass`, or `main`
for main-verb, copula, existential and coordinated VPs. An auxiliary accepts only a
complement further along the chain: perfect takes `prog|pass|main`, progressive takes
`pass|main`. *could have been read* and *is being read* parse, while *\*is having read*
and *\*is being going* do not. Adjuncts keep the `ord` of the VP they modify.

**Adjunct sites.** Adjuncts attach only to main-verb, copula or existential VPs
(`hd=main|cop|ex`), not to auxiliary VPs. Each adjunct therefore has one attachment
site, which avoids spurious ambiguity between *[will [attend … tonight]]* and
*[[will attend …] tonight]*.

## Limitations (known)

- Predicate-nominal number (*\*They are a student*) is not checked.
- Selectional restrictions beyond PP types are not modelled (*\*The table ate the book* parses,
  and so does *\*They laughed on the joke*, with *on the joke* read as a location).
- Duration NPs without *for* (*I waited an hour*) are not covered.
- Particle verbs (*turn off the computer*, Penn tag RP), correlative *either … or*,
  pronominal *one* and years written as digits are not covered.
- *wh*-questions cover adverbial wh-words, subject *who/what* and object gaps, but not
  preposition stranding (*Who did you listen to?*).
- No sub-clauses (by design of the project).
