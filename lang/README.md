# Foliage v5.6

Write sentences. The machine reads them.

Foliage is a programming language for a machine that does not know
what a person is thinking. People do not write commands.
People write sentences. The machine sees, asks, learns, sleeps,
and forgets.

## Run

```
python3 foliage.py examples/shogi.fol
python3 foliage.py examples/shogi.fol --state state.json
```

With `--state`, the dictionary, the margin, and the scenes stay after a restart.

```
python3 foliage.py --verify
python3 foliage.py --train text1.txt text2.txt --state state.json
```

`--train` reads long texts for growth. The text is not kept; only counts of
unknown words (basic-word candidates).

`python3 foliage.py --skcx boards/sample.skcx` opens a board file (scene and candidates). With `--write out.skcx` it writes the board back.

`python3 foliage.py --chew page.html` chews a raw page: it says what stays
(things, places, relations, who thinks what, reasons, order) and what is left
in the margin.

Every example in `examples/` has a `.out` file: what it should say.
`--verify` compares them. The Rust runtime must say the same.

## Write

One line is one sentence. A name, a colon, then the sentence.

```
John: I go to the shogi club after school.
John: We play shogi in the club room.
John: I want to win at shogi tomorrow.
Folly: What is shogi?
John: Shogi is a game. We play it in the club.
John: I go to the shogi club.
```

There is no start and no end of a program.
A scene starts with "Hi Folly." and ends with "Later."
The dictionary stays.

## What the machine does

- see: an unknown word goes to the margin. It is not an error.
- ask: after seeing an unknown word three times, Folly asks about it.
- learn: "Shogi is a game." teaches the word. Old lines can be read now.
- sleep: "Good night." Words not used fade. Fading is not deleting.
- forget: "Please forget shogi." The word is gone for good.
- that: "That is bad." That is the scene before, not one word.
- recall: "By the way, about shogi." No import. Say the topic,
  and the dictionary brings it back into the head, with what it
  thought before and the scene it was in.
- mean: "Shogi is a board game." A meaning can be a few words.
- not / want / may / if / because: kept as said, in the scene. Not facts.
- settle: "Shogi is a sport." after "Shogi is a game." is a mismatch.
  Folly keeps both and asks: "Is shogi a game or a sport?"
  The answer settles it.
- not: "Shogi is not a game." after "Shogi is a game." makes Folly ask
  "Is shogi a game?". A "not" answer sends the word back to the margin.

## Keep and fade

The machine guesses what it may forget, while it listens.

- A word used today does not fade at night.
- A word that comes again and again stays.
- A scene with feeling stays.
- A first time stays.
- A word seen one time, in a topic that moved on, fades.
- If the guess is wrong, the word comes back to the margin
  and Folly asks again.

Keep the end of the story. Let the small things fade.

## Not in v0.1

- more sentence forms
- more ways to see a mismatch
- more basic words in words.txt
- Rust runtime

Foliage (meaning) -> Python (runtime now) -> Rust (runtime later)

## The room
- Folly is the origin. A preposition places a thing from its anchor:
  on / under / in front of / behind / left of / right of / near / in.
  "me" is the one who speaks, "you" is Folly. "there" is far, "here" near.
- `--space` prints places. `--room` prints the room as Mermaid.
- `--from-mermaid file.mmd` reads a diagram (`A -->|on| B`) into places.
- where: from the words said, Folly weighs what kind of place this is
  (lang/places.txt) and asks "Is this a house?". Told, she expects the
  rest of it. A thing she cannot place she asks about: "Where is the desk?"
- chain: "The cup is in the box. The box is in the room." Folly can say
  "Is the cup in the room?" -> yes. near does not compose (relations.txt).
  A direction not told is shown as "?".
- properties: "The cup is red." "the big cup". One value per kind (color,
  size, shape); a second value is asked. "What color is the cup?"
- time: "Then", "after", "before" keep order, and order composes.
  "Which was first, A or B?" "What happened yesterday?" Told order
  without words is only a maybe.
- why: "A because B", "B, so A" keep a reason. "Why do I take a bike?"
  answers from what was told, and follows the chain. No reason told: she
  says she does not know.
- minds: "Mary wants / thinks / knows / said ..." is hers, not a fact of
  the room. "What does Mary want?" "Where does Mary think the cup is?"
  She does not suppose Mary knows what she knows.
- views: "on my left", "on Mary's right" use that person's side. A person
  who talks to her faces her. "Mary faces the door." sets the way. If the
  way is not known she asks "Which way does Mary face?".
- number: "Two cups are on the table." "I put three more cups on the
  table." "I take one." "How many cups are there?" She counts what was
  put and taken.
- same: "I move the cup to the box." "I paint the cup blue." it is still
  the cup. "Another cup is green." is a second one: "the second cup".
- rules: "If the cup is red, put it on the table." "When it rains, do take
  a bike." "When the door opens, ask who is there." Told rules wait; when
  the condition happens she acts and says why. do is only recorded.
- pointing: "It is red." means the thing just talked about (she says what
  she took it to be). "This cup" is the near one, "that cup" the far one.
- conditions: "If the cup is not red, ask why." "When it rains and the
  door opens, ..." "If A or B, ..." fire when the whole turns true.
- nested minds: "Mary thinks John thinks the cup is in the box." is Mary's
  idea of John, kept apart from what John thinks.
- places: "Kashiwa is in Chiba." "This is Kashiwa." "Where are we?" "Are
  we in Japan?" A name that keeps coming up: "Is this Kashiwa?"
- the room fades: a fact (where, what it is like, how many) nobody
  mentions fades, "I was told 3 days ago", and then leaves. Asking renews.
- reading holes: names are not asked about; can't / isn't / It's are read as
  can not / is not / It is; mum is mom. She asks one question per break.

## Fixed in bugfix 7
See examples/bugfix7.fol. Word lists for what is not a place or a name are in
words.txt (# not a place, # not a name).
