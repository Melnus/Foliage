# Milestones

- v0.1 Sentences run. see / ask / learn / sleep / forget / that.
  State stays with --state. Hi Folly. / Later. Recall by topic.
  Basic words in words.txt (251 words). Mismatch asks again.
- v0.2 not / want / may / if / because. Scene feeling is kept
  at Later. Examples: shogi, typhoon, flowers, topic, mismatch, rain.

- v0.5 Forget well. A word used today does not fade. Keep rises with
  repeat, first time, a scene with feeling, and That. A margin word seen
  once fades away. Scene feeling fades slowly, line details fade fast.
  A meaning can be many words. A line holds many sentences, read one by
  one. not / want / may / if / because are kept as said, in the scene.
  A mismatch is kept as candidates; Folly asks; the answer settles it.
  Expected output on each example (.out). python3 lang/foliage.py --verify

- v0.7 Coordinates are the cognitive space: kept places, near and
  far from Folly, people in the room, air with no place.

Order of growth (follows how a child's mind grows; one form at a time):
1. (done v1.5) Things have properties: color, size, shape ("The cup is red.")
2. (done v1.6) Before and after: order of scenes, yesterday / tomorrow, "then"
3. (done v1.7) Why: because / so as a chain, not only a note (cause and effect)
4. (done v1.8) Other minds: John wants, John said, John does not know. Not the same as Folly
5. (done v1.9) Seeing from another's place: left / right from John, not only from the room
6. (done v2.0) Number: how many things, put / take (quantity = things in a place)
7. (done v2.1) Same after change: it is still the cup after it moves (keeping identity)
8. (done v2.2) Rules and acts: "When / If ..., put / ask / do ...". A condition that
   is met changes a state or makes her act (put a thing, ask, do).
   Rules are told, never made up; she says what she did and why.
Space so far (in/on/near, composing, here/there, where am I) is the
earliest layer and is done enough to go on.

Next, one at a time:
- (done v2.3-v2.6) pointing words, not/and/or conditions, minds inside minds, place names.
- More sentence forms, by example (see OPEN: word forms like rains / saw).
- Weight numbers from real conversations:
  what should have stayed, what was fine to fade.
- Rust runtime. It must say the same as every .out.
- Framework: Folly and Luna life rhythm on top.
- v0.3 Links: words seen together get a line with weight.
  Sleep fades lines. Recall lights up neighbours.
- v0.4 Space: words get a place, linked words sit near,
  Folly at the middle, margin at the edge. --space

## Next batch (told after v2.6). One at a time, in order, by example and .out.

A. (done v2.8) Holes found in a trial reading (first, before training):
   - A name is not a word to ask about (Annabel, Neil).
   - Short forms: can't, don't, it's, I'm (the t, s, m must not go to the margin).
   - mum (UK) and mom (US) are one word. Days and holidays: Wednesday, Christmas.
   - Basic words missing: something everyone money nice fun great history life way machine.
   - Questions come six at a time. She needs a speaking budget: one question
     per break, the rest wait.
B. (done v2.9) Inward verbs (what she does inside, before she says anything):
   - wonder: ask a question inside. For an omitted, ironic, or split sentence,
     put "maybe this?" as a hypothesis in her head.
   - ponder: keep two things side by side and hold. When hypotheses or memories
     disagree she does not overwrite; she stays "thinking".
   - review: look back later. After a new definition or a correction, before
     sleep, look at old hypotheses and let go of the ones not needed.
C. (done v4.0; was moved last by 作者) Fillers (later in order): um, uh, well, like, you know. She does not ask about
   them when reading. When speaking they are a place to hesitate. Written
   markers are on the same shelf: Well, So, Now, Then, Actually, Basically,
   In fact, Of course, By the way, Anyway, Hmm. (By the way already works.)
D. (first step done v3.0: --train counts) Training: grow by reading (goal: university-level reading).
   - After the above, read children's English news sites, several, split by
     region: US (TIME for Kids, DOGO News), UK (BBC Newsround, First News),
     Europe (RTE News2Day, Space Scoop, ESA Kids).
   - A word that is often seen and not known is a candidate for a basic word.
     A scene sticks to a word. The articles are not put in this repository;
     she only counts and remembers.
   - Steps: children's news -> textbooks, picture books, introductions ->
     lecture notes, paper summaries.
E. (first step done v3.1: --chew) Position. Folly can chew a raw crawled page before it is packed into an AI.
   What stays: things, places, relations, who thinks what, reasons, order.
   Unknown words go to the margin, contradictions stay as candidates, what is
   not used is forgotten in sleep. It is compression of meaning, not tokens:
   what was not understood stays as a margin.
F. (first step v3.3) Textbook vol.1 and SKCX (from 作者's handover 2026-12-20).
   - Textbook vol.1: read with --train. Next: vol.2 (picture-book / intro level),
     lecture notes, paper summaries. Sources by RSS/API: DOGO News RSS, Science
     News Explores RSS, Simple English Wikipedia API, Gutenberg children's classics.
   - SKCX: a shared whiteboard file (.skcx, an epub-like zip: mimetype, scene.txt,
     board snapshot, human marks, candidates with reasons). Folly draws the
     scene as one picture, a person marks it (tap a thing = circle, thing to
     thing = arrow), she reads it back as candidates and confirms. Candidates are
     not merged; reasons are told / seen / guessed / undecided. Three small
     trials: two bottles, which is open; a cup in a box moved with the box;
     one vague line given candidates, not decided. Base maybe Excalidraw, never
     shown to the person.

G. (first step v4.2) Personality (from 作者's foliage_personality.md, 2026-12-20).
   Temper (curiosity, care: changes only when the same kind of experience
   repeats) -> memory (what happened, who said, how it felt, "it was interesting")
   -> interest / question (grows from memory; can be filled or can spread) ->
   action (talk, look up, wait). Sociability grows from "this person was fun" and
   can be quiet with a tiring person. Stamina: falls when she talks, returns when
   she sleeps, rises a little with fun, and falls less as she gets used to a person.
   Tired is not dislike. Not a growing game: no raising of parameters, numbers are
   [private]; it shows only as quiet or as talking first. Detailed memory about five days.
