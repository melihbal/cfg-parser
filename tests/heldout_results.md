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
