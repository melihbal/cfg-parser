I need a test set for an English sentence parser. Please write test sentences following the rules below. You have not seen the parser or its grammar, and that is intentional: I want sentences a teacher might naturally use to test it, not sentences chosen to make it look good.

## Scope (what the parser is supposed to handle)
- Simple English sentences with a single clause: no relative clauses ("the man who…"), no subordinate clauses ("because…", "when I came…", "I think that…") and no reported speech.
- Subject–verb–object word order.
- Four sentence types: declaratives ("I bought a present for my friend yesterday."), imperatives ("Do not listen to loud music."), yes/no questions ("Will you attend the meeting tonight?") and wh-questions ("When did you come here lastly?").
- Any tense or aspect: simple, progressive, perfect, passive, and modal verbs.
- End every sentence with ".", "?" or "!" as appropriate.

## Vocabulary
Use ONLY the words below. Regular inflected forms of the listed nouns, verbs and adjectives are allowed (plurals, -s, -ed, -ing, irregular past forms like "went" or "bought", comparatives and superlatives). The forms of "be", "have" and "do" are always allowed, as are the contractions "n't", "'s", "'m", "'re" and "cannot".

Pronouns: he, her, herself, him, himself, I, it, itself, me, mine, myself, ours, ourselves, she, theirs, them, themselves, they, us, we, you, yours, yourself, yourselves
Possessive pronouns: her, his, its, my, our, their, your
Determiners: a, all, an, another, any, both, each, either, enough, every, few, half, many, much, neither, no, several, some, such, that, the, these, this, those
Numbers: eight, eleven, fifty, five, four, hundred, nine, one, seven, six, ten, thousand, three, twelve, twenty, two
Nouns (singular; plurals are fine): advice, afternoon, airport, animal, answer, apple, art, author, autumn, baby, bag, ball, beach, bed, bicycle, bird, book, box, boy, bread, breakfast, bridge, brother, building, bus, cake, car, cat, chair, child, church, cinema, city, classroom, coffee, computer, concert, country, culture, day, dinner, doctor, dog, door, driver, english, epic, evening, exam, family, farmer, father, festival, film, fish, flower, food, football, forest, friend, fruit, game, garden, gift, girl, guest, history, holiday, home, homework, horse, hospital, hotel, hour, house, idea, information, island, job, key, king, kitchen, lake, lesson, letter, library, literature, love, lunch, magazine, man, market, mathematics, meeting, milk, minute, moment, money, month, moon, moonlight, morning, mosque, mother, mountain, movie, museum, music, nature, neighbor, neighbour, news, newspaper, night, novel, office, orange, parent, park, party, peace, pen, pencil, person, phone, photo, picture, player, poem, present, problem, queen, question, rain, restaurant, river, road, room, sandwich, school, science, sea, shop, sister, sky, snow, soldier, song, spring, star, station, story, street, student, summer, sun, sunlight, table, tea, teacher, time, town, toy, train, tree, university, village, water, watermelon, weather, week, weekend, window, winter, woman, work, worker, world, writer, year
Proper nouns: Ahmet, Ali, Ankara, Ayse, December, Elif, Europe, Friday, Istanbul, Izmir, January, John, June, London, Mary, Mehmet, Monday, Paris, Saturday, Sunday, Thursday, Tuesday, Turkey, Wednesday, Zeynep
Time words: today, tomorrow, tonight, yesterday
Verbs (base form; inflected forms are fine): admire, agree, answer, arrive, ask, attend, begin, belong, bring, build, buy, call, carry, catch, celebrate, clean, close, come, cook, cry, decide, depend, describe, die, do, draw, drink, drive, eat, enjoy, explain, fall, find, finish, fly, forget, give, go, grow, happen, hate, have, help, hope, know, laugh, learn, leave, like, listen, live, look, lose, love, make, meet, move, need, open, paint, plan, plant, play, prepare, protect, put, rain, read, remember, return, run, see, sell, send, shine, show, sing, sit, sleep, smile, speak, stand, start, stay, study, swim, take, talk, teach, tell, think, travel, try, understand, visit, wait, walk, want, wash, watch, win, work, write
Modal verbs: can, could, may, might, must, shall, should, will, would
Adjectives (comparative/superlative forms are fine): afraid, ancient, angry, bad, beautiful, big, black, blue, busy, careful, clean, close, cold, delicious, different, difficult, dirty, early, easy, empty, expensive, famous, far, fast, favorite, favourite, fifth, first, fourth, free, full, good, green, happy, hard, high, historical, hot, hungry, important, interesting, kind, large, last, late, local, long, loud, modern, national, near, new, next, nice, old, other, poor, popular, proud, quiet, ready, red, rich, sad, same, second, short, slow, small, special, sweet, tall, third, tired, traditional, true, warm, white, whole, wonderful, yellow, young
Adverbs: abroad, again, alone, already, always, badly, beautifully, carefully, early, easily, everywhere, extremely, fairly, fast, finally, first, frequently, happily, hard, here, home, lastly, lately, later, loudly, never, not, now, often, politely, pretty, quickly, quietly, quite, rarely, rather, really, recently, seldom, silently, slowly, so, sometimes, somewhere, soon, suddenly, then, there, together, too, usually, very, well
Prepositions: about, above, across, after, against, along, among, around, at, before, behind, below, beneath, beside, between, beyond, by, despite, down, during, except, for, from, in, inside, into, like, near, of, off, on, onto, out, outside, over, past, since, than, through, throughout, till, to, toward, towards, under, until, up, upon, with, within, without
Conjunctions: and, but, nor, or
Question words: how, what, when, where, which, who, whom, whose, why

## What to write
1. **60 grammatical sentences.** Make them natural and varied, the kind of sentences an English teacher would write. Mix sentence types (about 30 declarative, 10 imperative, 10 yes/no, 10 wh-questions) and lengths (3 to 12 words). Vary tenses, auxiliaries, negation, adjectives, adverbs, prepositional phrases, coordination ("and", "or"), possessives, numbers and time expressions. Avoid writing several sentences with the same pattern.
2. **40 ungrammatical sentences.** Each should contain exactly ONE error that a native speaker would clearly reject, while staying in scope and vocabulary. Spread them across many error types, for example:
   - subject–verb agreement ("*I buys a gift for my friend.")
   - determiner–noun agreement ("*I read a historical novels.")
   - tense clashing with a time expression ("*I will help my father yesterday.")
   - a missing or extra object, or the wrong kind of complement ("*I went the school.")
   - the wrong verb form after an auxiliary or modal ("*I was read the book.")
   - the wrong preposition for the verb ("*I went in the school.")
   - pronoun case, mass/count nouns, auxiliary order, wrong form in questions or negation, and any other types you think of.
   The list above is not exhaustive. Include error types I have not mentioned.

## Rules
- Do NOT reuse any of the example sentences above, or trivial variations of them.
- Every grammatical sentence must be fully acceptable standard English. If a sentence is borderline, leave it out.
- Every ungrammatical sentence must be clearly wrong, not just unusual or awkward.

## Output format
Return two plain-text blocks, with one sentence per line and nothing else on the line (no numbering, no quotation marks).

Block 1, starting with the line `# grammatical`: the 60 sentences.

Block 2, starting with the line `# ungrammatical`: the 40 sentences. Put a comment line `# <error type>` before each group of sentences that share an error type.
