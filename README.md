# Foliage

![Foliage](assets/icon.png)

Write sentences. The machine reads them.

Foliage is a programming language for a machine that does not know
what a person is thinking. People do not write commands, declarations,
or imports. People write sentences. The machine sees, asks, learns,
sleeps, and forgets.

```
Hi Folly.
John: I go to the shogi club after school.
John: We play shogi in the club room.
John: I want to win at shogi tomorrow.
Folly: What is shogi?
John: Shogi is a game. We play it in the club.
Later.
```

## Run

```
python3 lang/foliage.py lang/examples/shogi.fol
python3 lang/foliage.py lang/examples/shogi.fol --state state.json
python3 lang/foliage.py --verify
```

`--verify` runs every example and compares it with its `.out` file.

## Layers

1. Language: sentences, margin, dictionary, forgetting. `lang/`
2. Runtime: Python now, Rust later.
3. Framework: a life with a person. Folly, Luna, rhythm, trust. `dev/`

Build 1 -> 2 -> 3. Use 3 -> 2 -> 1. People see only the talk.

## Core

- see: an unknown word goes to the margin. It is not an error.
- ask: after three times, Folly asks.
- learn: "Shogi is a game." Old lines can be read now.
- sleep: "Good night." Unused words fade. Fading is not deleting.
- forget: "Please forget shogi." Gone for good.
- recall: "By the way, about shogi." No import. Say the topic.
- that: "That is bad." That is the scene before.
- mismatch: a different meaning is not written over. Folly asks again.

There is no start and no end of a program.
A scene starts with "Hi Folly." and ends with "Later."
The dictionary stays.

Not every story has an end. Keep the scene and its feeling.
Let the small things fade.
