# Foliage v0.6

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
```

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
