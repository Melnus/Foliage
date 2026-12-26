# Decisions

- 2026-12-21 Numbers that are secrets (phone, card, password, ID, address-like
  codes, keys) never reach her: the line is tagged first ([one's phone number]).
  She can talk about them as tagged things. What the tag stands for belongs to
  the security system (framework side), which gets the raw value by a hook.
  Real personal data still never enters the repository (examples use fake values).

- 2026-12-21 A quantity she cannot count (a few, half of) and a softened
  property (kind of red) are kept as said, in self.vague. She never turns
  them into a plain fact about one thing.

- 2026-12-20 Folly's bedroom is room 1 (home.txt "sleep:"). Luna goes through
  all rooms. Room 2 is "your room" (作者, last word): the room of the person she talks to
  ("you" is whoever talks to her), where things are kept and where you work
  (home.txt "owner: room 2 | you"). Not hers, and not Claude's.

- 2026-12-20 The home is data, drawn in draw.io (作者): areas are named boxes,
  doors are the small quarter-circle shapes, outside is the biggest box.
  home.txt is made from the plan, not written by hand. Folly starts in the
  living room; where each thing usually is (home.txt "usual") is a guess that
  what is told replaces.

- 2026-12-20 Luna is the model for acting without dialogue (作者): he does as
  he pleases, he does not say what he knows, but what he heard shapes what he
  does (goes to a new thing, plays, sleeps). Folly sees him by asking
  "What is Luna doing?". This is the pattern for later autonomous movement
  and non-chat behavior: listen, organize, act, never explain.

- 2026-12-20 Luna (作者): from bedtime a male black cat, Luna, answers in her
  place. What he gets is handed to her in the morning, but the memory
  (the lines, the scenes) is his; she only has the dream: the facts and a
  feeling of what it was about. A fact that clashes with hers is not taken.

- 2026-12-20 Personality (作者): temper first, then memory, then interest, then
  action. Sociability is a result of "talking to this person was fun", not a
  start value. Tired by stamina is not dislike. Nobody designs her: no
  parameters to raise; the numbers are private (FOLIAGE_PRIVATE=1 for debug).
  Detailed memory lasts about five days, then only the scene feeling and the
  conclusion remain.

- 2026-12-20 Every held candidate says why: [told] someone said it, [guessed]
  she made it from a frame, [undecided] it was drawn or asked and nobody said
  which. [seen] is kept for a sensor and is never said without one: with no
  sensor she does not pretend to have observed the outside.

- 2026-12-20 SKCX marks are fixed shapes (Mermaid), never hand lines. Hand
  drawing would need line recognition. ((box)) is a circled thing, A --> B an
  open arrow, A -->|move| B an arrow already said to mean move. The meaning
  (join / move / look) stays in the words, not in the shape. marks.txt was
  only a first sketch; the board is annotations/board.mmd.

- 2026-12-20 wonder is a guess inside her head (lang/frames.txt: verb ->
  kind). It is never written into the dictionary; review lets it go.
  ponder holds two places for one thing; asking and the same answer twice
  settles it. Counts are not ponder.

- 2026-12-18 Core: behave at about a seven-year-old level of cognition,
  look at allowed history and sites in idle time, ask "what is this?"
  at break time, learn by itself. The dictionary can truly forget.
  That is the difference from other AI.
- 2026-12-18 Five functions: see / margin / ask / learn / forget.
- 2026-12-18 People write sentences only. The machine reads and
  explains the meaning back. Programming pain stays with the machine.
- 2026-12-18 Foliage -> Python -> Rust.
- 2026-12-18 Simple English vocabulary is enough. Do not force Japanese.
- 2026-12-18 Simple enough for an elementary-school class.
  Core words: see / ask / learn / sleep / forget.
- 2026-12-18 Samples are John and Folly, dialogue in Simple English.
- 2026-12-18 Symbols cost tokens. Keep only the colon after a name.
- 2026-12-18 No declaration, no end. Hi Folly. / Later.
- 2026-12-18 No import. Say the topic; the dictionary brings it back.
- 2026-12-18 Not every story has an end. Do not invent one.
- 2026-12-18 Correction is mismatch detection. Ask again, do not overwrite.
- 2026-12-18 Ambiguity stays weighted. It is not an error.
- 2026-12-18 Icon: green leaf stem and F, assets/icon.png.
- 2026-12-18 Memory is a graph, not definitions. Only words seen
  together get a line. Lines fade in sleep. That keeps it light.
- 2026-12-18 Body: words stick to scenes, not logic. Senses may be
  time, place, light, movement, battery, screen. See OPEN.
- 2026-12-18 Mermaid and math notation are allowed from the start
  to show the head. The machine draws; people do not write them.
- 2026-12-18 Words are things in a 3D room, not only text.
  Where am I, who am I with, what is near: that is the scene.
- 2026-12-18 Things and air are different. Things get a place
  in the room. Air (feeling, time, wish) hangs over the scene.
- 2026-12-19 Weight starts at 1 and cannot rise. So "weight rises with
  repeat, feeling, first time, that" is kept as keep: more keep, slower
  fade. A word used today does not fade at night.
- 2026-12-19 A sentence is the unit. One line may hold many sentences;
  they are read one by one. Feeling and first time are about the line.
- 2026-12-19 A meaning is up to four words, cut at a joining word.
  Same head word (board game / game) is not a mismatch: the more exact
  one wins. A different head (game / sport) is a mismatch.
- 2026-12-19 not / want / may / if / because are claims, not facts.
  They are kept as said, in the scene, and fade with the line details.
  "may not" is a maybe, not a plain no.
- 2026-12-19 A mismatch keeps every candidate. Folly asks at the end.
  An answer after the question settles it; what it thought before stays
  as a trace ("I thought before"). An answer not in the list is a new
  candidate and Folly asks again.
- 2026-12-19 Each example has a .out file: what it should say. Rust must
  say the same. python3 lang/foliage.py --verify
- 2026-12-19 "X is not a Y." clashes only when Y ends the known meaning.
  Then both are kept as candidates ("a game" / "not a game") and Folly
  asks. A "not" answer unlearns the word (back to the margin) and keeps
  what it is not. About an unknown word, the denial waits in "denied" and
  a later clashing teaching goes through the same question.
- 2026-12-19 Space is the cognitive space, not meaning vectors. A
  preposition is a direction from its anchor (x right, y front, z up).
  Folly is the origin. I/me is the speaker, you is Folly. A diagram
  (Mermaid) and a sentence say the same thing: both go through
  place_relation. Exact numbers are placeholders; the relations are kept.
- 2026-12-19 Where am I is a hypothesis with a weight, like any other.
  Words expected in a kind of place (lang/places.txt) add to a guess; a
  strong guess is asked, never decided; a guess left alone fades in sleep.
  Told "This is a house." she expects the rest of a house and draws it
  dashed. An anchor she cannot place is asked about, not invented.
- 2026-12-19 A place is known only if told from Folly (here, there, behind
  you, in front of you) or from something known. Else --space prints "?"
  and how far, not a direction. A told place makes everything put by it
  known. Composing relations (in, left of, ...) is a table, relations.txt.
- 2026-12-19 A thing has one value for each kind of property (color,
  size, shape). A second value is a second hypothesis, asked like a
  mismatch. Properties belong to the word "cup", not to one cup: two
  cups are not told apart yet.
- 2026-12-19 Order is what was said (then, after, before), kept as events
  and composed. Told order without words is only "maybe". A day word puts
  an event on a day; days come before words. An event is a clause as
  said, not parsed; "after school" is not an event (one word).
- 2026-12-19 A reason is told, never guessed. "A because B" and "B so A"
  are the same edge: B is why A. Edges compose (the reason of the reason),
  as far as three steps. A clause matches a question if the question's
  words are all in it (forms by stem). When no reason is told Folly says
  so; she does not make one up.
- 2026-12-19 What a person wants, thinks, knows or said is kept under
  her name, apart from the room's facts. A sentence about a mind never
  places or colors a thing. Folly does not suppose another mind knows what
  she knows. I is who speaks, you is Folly, he/she is the last person named.
- 2026-12-19 Left and right belong to a person. I/you/names with 's
  (on my left, on Mary's right) use that person's own side; plain
  "left of the table" is the room's, from Folly. A person who talks to
  her faces her until told otherwise. If a way is not known she asks
  which way (or where) rather than guess.
- 2026-12-19 A number belongs to a thing in a place (cup on table), and
  changes when something is put or taken. A number she was not told is
  not guessed. "Two and three is five" is checked by counting. Numbers
  are words zero..ten and digits; larger and fractions come later.
- 2026-12-19 A thing keeps its self when it moves or changes (properties
  stay, the old place or color is kept as "was"). Another X is a new one
  with its own name (cuptwo inside, "second cup" for people). Without
  "another" the word is the first one.
- 2026-12-19 A rule is told, never made up: "When/If A, put / ask / do /
  say B". A condition about the room fires when it turns true (not while it
  stays true); a condition about what happens fires when a sentence says
  it. A rule keeps its weight longer than a line. A fired rule is an act
  and a reason ("Why did you ...?"). The rule sentence itself is not a fact.
- 2026-12-19 "It" is only a thing in the places where a thing goes (it is
  red, it is on the table, move it, is it red). It is the first thing of
  the last sentence. Weather "it" is left alone. This/that choose by
  distance from Folly among cups she has a place for. She says what she
  took it to be ("it = the ball") so a person can correct her.
- 2026-12-19 A condition is "or" of "and"s. A state part (the cup is red,
  the cup is not red, the cup is on the table) is true or false now; an
  event part (it rains) counts once it happens and is spent when the rule
  fires. A rule fires when the whole turns true, not while it stays true.
- 2026-12-19 A mind inside a mind is kept in the one who holds the idea
  (Mary's idea of John), never merged with what John says himself; she
  says if they differ. A name used as a place (in/at/to Name, This is
  Name) is a place name, not a word to ask about. Where she is is told or
  asked, never assumed; nesting is "in", and it composes.
- 2026-12-19 Every fact of the room carries the day it was last said,
  changed or asked about. 3 nights: she says how long ago. 8 nights:
  it leaves. Words, persons and place names stay (they are the language,
  not the scene). Numbers are placeholders.
- 2026-12-19 She speaks one question per break (ASK_BUDGET = 1, a
  placeholder). The others wait, and are not marked asked. A capital word
  inside a sentence, or one that starts a sentence and has a verb after it,
  is a name; "X is a ..." still teaches a word. Spelling of a region
  (mum/mom, colour/color) is the section "same as" in words.txt.

- 2026-12-21 Relations in relations.txt (and comparisons) never go round. She
  does not keep the second one; she asks which is right.
- 2026-12-21 he/she is the name just before. A ship or boat is "she" by custom,
  when no name competes. Two readings: she asks.
- 2026-12-21 One thing said in two words is found by rule (before another word,
  or said again), never by a list. She asks; yes or no is remembered.
- 2026-12-21 A rule with an act she may not do herself is kept as told.
- 2026-12-21 [forget: ...] is the one exception to "symbols are only the colon".
- 2026-12-21 Story or real is not decided yet (no real data to compare). Later:
  who said it, what supports it, and "usually" causes kept as [guessed].
- 2026-12-21 Each fact of the room keeps who told it and the day. "Who told
  you ...?" / "How do you know ...?" answer with it; a chain shows each link.
- 2026-12-21 "usually" only guesses ([guessed]). It never writes a fact.
- 2026-12-21 The sky (raining, sunny) and the heat (cold, warm) are two things.
