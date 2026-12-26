# Foliage spec

## Problem

Ordinary languages are made because writing commands is hard for people.
Foliage is the other way: the machine cannot read people.

The AI-era problem is remembering everything. Space is finite.
Unused words must fade. How to forget well matters more than
how to remember.

## Core five

1. see: look only in the allowed scope. Unknown goes to the margin.
2. margin: keep unknowns and mismatches. Do not throw them away.
3. ask: when the margin grows, ask. Within a speaking budget.
4. learn: answers grow the dictionary. Old lines can be read again.
5. forget: unused words fade. Wrong words can be deleted and relearned.
   Sleep is organising, not erasing.

Trust, quarantine, allowed scope, and must-ask actions are guardrails.
Folly and Luna are the face of asking.

## Language

- People write sentences in Simple English. Name, colon, sentence.
- Symbols are kept to the colon after a name. Symbols cost tokens.
- Basic words: lang/words.txt. A word not there goes to the margin.
- Hi Folly. starts a scene. Later. ends it. The dictionary stays.
- By the way, about X. brings X back. No import.
- That is bad. That is the scene before, not one word.
- not / want / may / if / because link sentences.
- A mismatch is not written over. Folly asks again.
- Not every story has an end. Keep the scene and its feeling.

## Memory

- Scene feeling fades slowly. Line details fade fast.
- Keep rises with repeat, feeling, first time, and that. A word with
  more keep fades slower. A word used today does not fade at night.
  (Weight starts at 1 and cannot rise, so the rise lives in keep.)
- Sleep fades weight. Under the floor, a word leaves the head.
- A word seen once, in a topic that moved on, slips out of the margin.
- It is not deleted. Say the topic and it comes back.
- If the guess is wrong, it returns to the margin and Folly asks.

## Layers

1. Language: meaning and sentences.
2. Runtime: Python now, Rust later. Same examples, same meaning.
3. Framework: Folly, Luna, life rhythm, trust, quarantine.

Build 1 -> 2 -> 3. Use 3 -> 2 -> 1.

## Pictures and math

Mermaid and math notation are allowed from the start, as the way
to show the head. People do not write them. The machine draws them.

    graph LR
      club ---|0.6| shogi
      shogi ---|0.6| win

Weight: w' = w * 0.7^days in sleep. Under 0.1, the line is gone.
Together again: w' = min(1, w + 0.3).
Inside, lines stay light: word, word, weight. Mermaid is only
the picture shown to people, because symbols cost tokens.

## Space

The head is a room. Words are things with a place.
Linked words sit near. Folly is at the middle.
Margin words wait at the edge. A scene is who is here,
where Folly is, and which words are near her now.
No picture is needed. A place is enough to think with.
Words are of two kinds. Things have a shape and a place:
flowers, bike, school, rain. Air words have none: happy,
want, tomorrow, a promise. Things go in the room. Air hangs
over the whole scene. Do not put air in a place.
This is not a meaning vector. A vector says how alike words are.
A cognitive space says where Folly is, who is here, which things
are near, and what air hangs over the scene. Distance comes from
living together in scenes, not from likeness in a dictionary.

## Body and sensors

The same room takes sensors. On a phone: time, light, place,
moving or still, battery, screen. On a robot: camera, distance,
touch, its own place and facing. Things seen by sensors go in
the room. Light, warm, loud, tired go in the air.
A word learned in a scene keeps that scene. That is the body.

## A subject

Ordinary languages have no one inside. The same program means
the same thing for everyone. Foliage has a subject: Folly.
I, you, here, now, that, near, far only mean something from
where she stands. Two Follies who lived different scenes
do not have the same dictionary. That is not a bug.

Coordinates are the cognitive space, not a picture of it. A place is
kept: near means in Folly's scene, used, learned, recalled, or kept
by feeling; far means faded in sleep. Margin waits at the edge.
Air words have no place. Sensors will put things in this same room.
