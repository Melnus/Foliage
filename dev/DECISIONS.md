# Decisions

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
