# Foliage v0.2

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

With `--state`, the dictionary and the margin stay after a restart.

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
  and the dictionary brings it back into the head.

## Keep and fade

The machine guesses what it may forget, while it listens.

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
