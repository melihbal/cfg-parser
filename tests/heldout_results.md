# Held-out evaluation log

Sentences in `heldout_grammatical.txt` / `heldout_ungrammatical.txt` were written by a
different LLM from the vocabulary list in `docs/test_sentence_prompt.md`, without access
to the grammar. Sentences containing words outside the list (the generator broke the
vocabulary instruction) are reported separately, because they test the lexicon rather
than the grammar.

## Run 1: baseline (commit 907dd2f, before any change prompted by this set)

| Set | Total | Out-of-vocabulary | In-vocabulary correct |
|---|---|---|---|
| grammatical (should be accepted) | 60 | 14 | 38 / 46 = 82.6% |
| ungrammatical (should be rejected) | 40 | 6 | 31 / 34 = 91.2% |
| overall | 100 | 20 | 69 / 80 = 86.3% |

Errors (in-vocabulary):
- wrongly rejected: "Mary has already finished her mathematics homework." (pre-verbal *already*),
  "The children were watching a film after dinner." and "We visited the historical museum
  after lunch." (meal nouns not usable as time), "The train arrived at the station very late."
  (*late* only an adjective), "Do not leave your bag outside." (*outside* only a preposition),
  "Where did Mehmet put the black bag?" (no PP gap), "How many students attended the meeting
  yesterday?" (no *how many*)
- wrongly accepted: "*She read a interesting book." (a/an not modelled), "*She has arrived
  tomorrow." (present perfect treated as present), "*We will finish the homework last night."
  (noun-compound rule built "homework last night" as an NP)

## Changes made after run 1
- a/an agreement (`init` feature on words, carried through NOM/ADJP)
- present perfect gets `tense=perf`: compatible with already/recently/lately/now/tonight/today,
  not with yesterday or tomorrow
- noun compounds rewritten as on the course slides (`Nominal -> Nominal Noun`, bare nouns only)
- aspectual adverbs (`already`, `recently`) can precede the verb
- meal/event nouns (dinner, lunch, meeting, ...) can head time PPs ("after dinner")
- `late`, `outside`, `inside`, `anywhere` added as adverbs; degree adverbs modify time adverbs ("very late")
- PP-complement gap for *where* questions ("Where did Mehmet put the bag?")
- *how many / how much* (WHADJP); quantifiers many/much/few/several retagged JJ (as in PTB)
  with number/count agreement
- *take* gets the "take X to Y" frame
- vocabulary used by the generator but missing from the lexicon was added (clearly, feed,
  become, little, paper, team, anywhere, perfectly, glass, aloud, hand, let, damage, discuss,
  reach, approach, say, suggest, joke), with new frames `adjp` (become, look) and `np_vp` (let)

## Run 2: after the changes above

| Set | Total | Out-of-vocabulary | In-vocabulary correct |
|---|---|---|---|
| grammatical | 60 | 0 | 60 / 60 = 100% |
| ungrammatical | 40 | 0 | 39 / 40 = 97.5% |

Remaining error: "*They laughed on the joke." is accepted, with *on the joke* read as a
location adjunct. Rejecting it needs selectional restrictions (a joke is not a place),
which the grammar does not model.

**This set has now been used for development, so run 2 is no longer a held-out score.**
Use a fresh set for the final evaluation.

---

# Held-out set 2 (`heldout2_*.txt`)

A second, fresh set from the same prompt, scored before any change.

## Run 1: baseline (commit b7bd73d)

| Set | Total | Out-of-vocabulary | In-vocabulary correct |
|---|---|---|---|
| grammatical | 60 | 24 | 30 / 36 = 83.3% (30 / 34 = 88.2% without the 2 sentences that contain sub-clauses) |
| ungrammatical | 50 | 7 | 42 / 43 = 97.7% |
| overall | 110 | 31 | 72 / 79 = 91.1% |

Notes: *milks* and *advices* are rejected by the lexicon because the analyser has no plural
for these mass nouns; this is counted as a correct rejection. "Her mother was preparing dinner
when I arrived." and "Close the door before you leave." contain sub-clauses, which are out of
scope for the project, so rejecting them is the intended behaviour.

Errors (in-vocabulary, in-scope):
- wrongly rejected: "My sister has never visited Europe before." (*before* not an adverb),
  "Carry these boxes into the kitchen." (no object + direction frame for *carry*),
  "Is the restaurant open on Sunday?" (*open* only a verb), "How often does your brother
  visit the museum?" (no *how* + adverb)
- wrongly accepted: "*She does not never visit the museum." (double negation)

## Changes made after run 1
- double negation blocked: *never* marks its VP `neg=yes`, and *not* cannot combine with it
- *before*, *ever*, *yet*, *overnight* added as adverbs (*yet*/*before* compatible with the perfect)
- *carry* gets "carry X into/to Y"; *open* added as an adjective; *how often / how quickly* (WHADVP)
- object + adjective frame `np_adjp` (*keep the room clean*) and adjective coordination (*clean and quiet*)
- missing vocabulary added (event, field, heavy, display, painting, get, final, publish, serve,
  grandfather, grandmother, language, keep, name, dish, choose, camera, light, competition,
  invite, wall, ring, smell, useful, singer, midnight)

## Run 2: after the changes above

| Set | Total | Out-of-vocabulary | In-vocabulary correct |
|---|---|---|---|
| grammatical | 60 | 2 (*1995*, *Turn*) | 55 / 58 = 94.8% |
| ungrammatical | 50 | 3 (*deliciously*, *informations*, *furnitures*) | 47 / 47 = 100% (incl. *milks*, *advices*) |

Remaining grammatical failures: the two sub-clause sentences (out of scope by design) and
"Choose either the red book or the blue one." (correlative *either … or* and pronominal *one*
are not covered). Particle verbs (*turn off*, Penn tag RP) and years (*1995*) are also not covered.

**Set 2 has now also been used for development.**
