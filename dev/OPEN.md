# Open

- Tags: shapes are guesses for several countries, not complete (no IBAN, no
  names, no street addresses). A name or an address is not a number and is
  not tagged yet. A password said without "password is" is not caught.
  The vault is only a hook; no security system behind it. "[one's phone number]"
  does not yet say whose (the owner is kept in told_tag, not in the tag).

- Home: the plan gives rooms and doors, not furniture (usual items are my
  guess in home.txt). Room sizes are in the file but not used (no distance).
  Folly walks since v5.1 (I go to ...), but she does not choose to walk on her own; a
  thing told in a room ("The cup is in the kitchen.") is not yet a room of its
  own. Her room is room 1; room 2 is your room (decided). "Your room" as a spoken name for room 2 is not read yet; the owner is "you", not a named person, so with two talkers it is unclear whose it is. Outside is one place.

- Luna acts only when a clock line comes (and the ball he plays with moves; nothing else he does changes the world). No real time. His whims are a hash
  of the day and tick, not a temper; he has no like or dislike of things, no
  memory of what he did before, and does not walk (no path, no time to get
  there). An action does not change the world (the ball does not move when he
  plays with it). This is the first form of "act without dialogue".

- Luna: he is only a second reader with the same words; he has no character
  of his own yet (cat talk is "Mew." only), no stamina, no liking. A dream
  that clashes is told, not kept as a candidate. She cannot ask Luna "What
  did you hear?" and he cannot be asked by name.

- Bedtime: time comes only from sentences ("It is 8:30 pm."). No real clock
  yet (a runtime or frame job). A late night (staying up) and a nap are not read.
  She sleeps even in the middle of a talk; a person cannot ask her to stay.

- Personality: only stamina and liking per person are in (heart). Not yet:
  temper that moves slowly with repeated same-direction experience; interests
  and questions that grow from memory; "I looked it up and it was interesting"
  as a memory; choosing to talk, look up or wait from interest strength; getting
  used to a draining person lowers the cost (ease is in, but "tired" has no
  recovery rule). Detail memory is about a week in the code; 作者 says five days.

- Fillers: "like" is let go only between commas (", like,"); "I like cats"
  is the verb. "I mean" and "kind of" are not read as fillers. Speaking has one
  hesitation word (Hmm,) and no "Well,", no pause length, no "um" of her own.

- [seen] is never used: there is no sensor. When one comes (camera, screen
  reading), what it observes will be [seen], and it will not outrank [told].

- SKCX: only reading is done (scene + candidates). Not done: annotations
  (circle on a thing, arrow between things), writing the board back, the
  board itself (tap and draw). Trial 1 (two bottles, which one is open) works
  in sentences (v3.4). Trial 2 (move a box with the cup in it) works in
  sentences (v3.5). Trial 3 (one vague line as candidates) works in sentences
  (v3.6). The marks file is plain text, made by hand: no board draws it yet.
  Writing the board back works (v3.9). Not done: a mark that points at a
  place; the board that shows the Mermaid and lets a person add shapes; a
  circle that is later removed.
- Textbook: domain words (hydrogen, crust, ...) stay candidates; whether they
  go to words.txt or are asked in a scene is not decided.

- Chew: a command, not yet a sentence form. Real crawled pages (long, noisy,
  lists, tables) are not tried. What stays is counted, not yet written out as
  a pack for an AI.

- Training: only counts so far. Candidates are not yet moved into words.txt
  (a person decides). Scenes do not yet stick to the candidate words. The
  step to textbooks and papers needs sentences read for meaning, not only counts.

- wonder only reads verb frames (frames.txt). Omitted words, irony and
  split meanings are not detected yet. ponder covers one thing in two
  places, props and mismatch. review only lets go of wonders and held places.

- Weight numbers are placeholders: repeat, feeling, first time, that,
  sleep decay, floor, keep slows, margin fade, scene feeling and line
  fade (constants at the top of foliage.py). Decide by running
  conversations.
- How many basic words? About 1,100 now (words.txt, from reading). Simple English is about 1,000; the textbook shows what is still missing.
- Scene memory: what exactly stays when there is no end to the story?
- Mismatch: which mismatches are worth asking about?
- Date importance: a typhoon date is low, a first-flowers date is high.
  Importance is later use times cost if forgotten.
- When does Folly ask? Speaking budget, meal time, declines.
- Trust, quarantine, allowed scope: framework layer, not language.
- Body: people do not learn language by logic. Words stick to a body:
  hunger, pain, dark, rain, going, waiting. Foliage has no body yet.
  It may need senses it can read: time, place, light, movement,
  battery, screen on and off. A word is kept with the scene it was in.
- Negative teaching only checks the end of a meaning ("not a game" clashes
  with "board game"). "Shogi is not a sport." after "game" stays a claim.
  Should Folly ask more often? What about "no longer"?
- A scene keeps its sentences until the line details fade (about a week
  at the placeholder numbers). Real talk is private. What should never
  be kept at all?
- A claim ("I want to win") is kept with the scene. When does a wish
  come true, or stop being true? Not yet.
- Space: a thing has a direction from its anchor, but the anchor's own
  direction from Folly is still a hash until someone says where it is.
  Should Folly ask "where is the table?" (a margin for places)? Sensors
  should replace the hash. Left/right depends on who faces whom: today
  it is the room's left, not the speaker's.
- Mermaid in: only edges "A -->|prep| B" and "A -- prep --> B". Boxes,
  subgraphs and arrows with other meanings are not read yet.
- Place names: "Is this Chiba?" needs a map of the world, not a house.
  Same shape (guess, ask, settle) but where do names and nesting
  (town in prefecture) come from? Told by people, drawn as a map.
- A told place ("This is a house.") stays until told otherwise. When
  does Folly think she moved? Several rooms in one house, floor plans.
- A hash direction is still kept inside for unknown places (to hold a
  distance), but never shown. "on" and "at" do not compose; is that right
  for "cup on table, table on floor"? Asking back "Where?" when a chain
  is only partly known.
- Properties: "the cup" is one cup. Two cups (a red one and a blue one)
  need identity: this cup, that cup. Also a cup can change color (paint).
  Properties do not fade yet. Words like "hot", "heavy", "soft" are not
  in properties.txt; a margin word that behaves like an adjective
  ("The cup is X.") should be asked, not guessed.
- Events are clause strings. "I go to school" and "I went to school" are
  two events; tense and word forms of verbs are not joined. Same for who
  did it (I / you / John). How long ago, "last week", "at 3 o'clock",
  and "while" (at the same time) are not read yet.
- Why: two different reasons for one effect are listed together; are they
  alternatives or both true? A reason is not checked against facts (if
  "I am sick" is later denied, the reason stays). An answer to her own
  "Why ...?" ("Because it is cold.") is read since v4.1. Habit and cause ("it
  always rains in June") are not told apart from one event.
- Minds: A belief is not checked against the room, so Folly cannot yet say "Mary
  is wrong" (she can show both). Do people forget what others want at the
  same speed as lines? Names with no mind sentence are still unknown words.
  "he"/"she" is the last person named, which can be wrong: ask when two.
- Views: a person who stops talking to her may turn away; "John turns
  around" is not read. "In front of me" from a speaker whose place is not
  told falls back to the room's front. Pointing words (this, that, over
  there) from another person's place are not read.
- Number: counts do not fade or get forgotten yet; do they stay when she
  sleeps? "A few", "many", "half", "twice" are not numbers she reads.
  Counts per place do not know that "the box" and "in the box" is one
  place when the thing moves. Multiplying and dividing are not read.
- Identity: the second cup is named inside as cuptwo; recalled scenes show
  the inner name. Two things
  with the same color are told apart only by "another". Break, melt, grow
  (a thing that stops being itself) are not read. Up to three of a kind.
- Rules: a rule that needs a number ("when there are three cups") is not read. Acts are
  only recorded; which acts are allowed, and when she must ask first,
  belongs to the frame (trust, scope). Two rules that clash are both kept.
  Taking a rule back works ("Forget the rule about the door." v4.1).
- Pointing: when the last sentence has two things ("The ball is on the
  table"), "it" is the first, which can be wrong. She says what she took;
  no correction form yet ("No, the table."). "They", "these", "those",
  "there" from another person's place, and pointing with no words are not read.
- Conditions: ("not" on an event and "unless" are read since v4.1) brackets
  and a mix like "A or B and C" beyond and-before-or, and a time limit
  ("within a day") are not read. A not-known state ("the cup is not red"
  when its color was never told) is false: she does not assume.
- Minds: three deep (Mary thinks John thinks Sam wants) is not read; he/she
  inside a mind is the last person named. Mary's idea is not checked
  against John's later words.
- Places: names are lower-cased inside; "Tokyo" and "tokyo" are one. No
  names of the world are built in (nothing about Chiba or Japan is known
  until told). "North of", distances between places, and a place that
  has two parents (a city in two prefectures) are not read.
- Room fading: 3 and 8 nights are guesses. Should a fact with feeling
  (a happy scene) last longer, like scenes do? Rules and instances still
  do not fade by this; minds and reasons fade with the lines.
- Names: a name that starts a sentence and has no verb after it is still
  asked about. Is a name a person or a place? She does not ask yet.
  Short forms: 's after a name (Neil's) is possessive; "let's", "o'clock",
  "ma'am" and quoted words are not read. Budget: which question is worth
  asking first (a contradiction? a word seen three times?) is only the
  order of the code.

- C (missing, still quiet): "Yesterday John went home." day-placed moves. (weather, comparatives, friends done in v5.6)

- Textbook misreadings left after bugfix 11: "in Herodotus" (a name ending in -us) is still a place.
  "The news came to Tokyo." is no longer read as a place (an abstract subject + "came to" means it came into
  someone's mind). Long story sentences can still give a reason that is two clauses of talk.

- Plan after bugfix 11 (2026-12-21): first read ordinary sentences correctly; add no new features, fix only known bugs.
  Special usage is kept apart from the ordinary reading and is not read now: poems and songs (broken word order,
  lines cut in the middle), old forms (thee, thou, o'er), idioms (at once, in common, came to), titles
  ("The Mice in Council"), quotes, and names that look like works or authors ("in Herodotus"). A few small tables for
  them are already mixed into the ordinary reading (old pronouns, ages, languages); do not grow them. Decide later
  how a separate reading is told which kind of text it has.
- How to check after any change: python3 lang/foliage.py --verify, then python3 dev/chew_textbooks.py DIR ...
  and read the lists (places, people, relations). Counts alone do not show these bugs.

