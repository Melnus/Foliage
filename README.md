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

## What she can read now (v4.1)

41 examples in `lang/examples/`, each with its expected output.
`python3 lang/foliage.py --verify` says they all still match.

- A room: things on, in, under, behind. Left and right from where
  a person stands. A box with a cup in it can be moved, and the
  cup goes with it. The room fades too if nobody mentions it.
- Properties, number, the same thing after a change (moved, painted).
- Order (before, after, then) and reasons (because, so, why).
- Other minds: what Mary wants, thinks, and does not know, kept
  apart from facts. A mind inside a mind.
- Rules: "If the cup is red, put it on the table." Conditions with
  not, and, or, unless. "Forget the rule about the door."
- Pointing words: it, this, that. A correction ("No, the table.")
  is read again, not written over.
- Place names: Kashiwa in Chiba in Japan. "Where are we?"
- Inward verbs: wonder, ponder, review. Candidates are held side
  by side, with why they are held: [told], [guessed], [undecided].
- Fillers: um, well, you know are let go, not asked about.
  Before a hard question she says "Hmm, ...".

## Training and chewing

```
python3 lang/foliage.py --train a.txt b.txt --state state.json
python3 lang/foliage.py --chew page.html
```

`--train` reads long texts. The text is not kept; she keeps how
often an unknown word came up and what it sat next to, then lists
basic-word candidates. The aim is university-level reading, reached
in steps: children's news first, then harder texts.

`--chew` reads a raw page and says what stayed: things, relations,
who thinks what, reasons, order. Unknown words stay in the margin.
She chews a page before it goes into an AI: meaning, not tokens.

## SKCX boards

SKCX (Sketch, without the e, tch written cx) is a shared whiteboard.
She cannot be given a body, but at least on a whiteboard the person
and Folly can point at the same thing.

```
python3 lang/foliage.py --skcx lang/boards/arrow.skcx --write out.skcx
```

A `.skcx` file is one container (like epub): the scene in sentences,
the board, a person's marks, candidates with their sources.
Marks are fixed shapes, not hand lines: circle a thing, draw an
arrow from one thing to another. An arrow stays join / move / look
until the person says which. Ambiguity lives in the meaning,
not in the shape. It is not for learning to draw.
