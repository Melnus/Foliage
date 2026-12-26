# Log

- 2026-12-19 v1.8 Other minds. Reported by example (--verify, twenty-three
  examples say what their .out says). Can be read now:
  - "Mary wants a red cup." "Mary thinks the cup is in the box." "Mary does
    not know the cup is on the table." kept as hers, not as facts         mind.fol
  - "The cup is on the table." and "Mary thinks the cup is in the box."
    live apart: "Where is the cup?" -> on the table; "Where does Mary
    think the cup is?" -> in the box (a false belief)                      mind.fol
  - "What does Mary want?" "Who wants a red cup?" "Does Mary know ...?"   mind.fol
  - Not told: "I do not know if Mary knows that. I was not told". She does
    not suppose Mary knows what she knows                                  mind.fol
  A name that someone wants/thinks/knows is a person, not a word to ask.

- 2026-12-19 v1.7 Why. Reported by example (--verify, twenty-two examples say
  what their .out says). Can be read now:
  - "I do not go to school today because I am sick." "I am sick because I
    did not sleep." "It rains, so I take a bike." kept as reasons         why.fol
  - "Why do I not go to school today?" -> because i am sick (i did not
    sleep): the reason of the reason, a chain                             why.fol
  - "What happened because I did not sleep?" -> so i am sick (i do not go
    to school): the way forward                                           why.fol
  - "Why am I tired?" with no reason told -> "I do not know the reason"   why.fol
  Reasons fade with the lines that said them.

- 2026-12-19 v1.6 Before and after. Reported by example (--verify, twenty-one
  examples say what their .out says). Can be read now:
  - "I wake up. Then I eat lunch." "After I eat lunch, I go to school."
    "I play shogi before I go home." order is kept and composes            order.fol
  - "Which was first, I wake up or I go to school?" -> by the chain        order.fol
  - Not said: "maybe ...: I was told it first. Nobody said the order"       order.fol
  - "It rained yesterday." "What happened yesterday?"                       order.fol
  - "What happened after I wake up?" lists what follows, by the chain      order.fol
  typhoon.out changed: "Then a mail came ..." is now an order.
  What happened fades like the line details; order words go with it.

- 2026-12-19 v1.5 Things have properties (first step of the growth order).
  Reported by example (--verify, twenty examples say what their .out says).
  Can be read now:
  - "The cup is red." "The big cup is on the table." color, size, shape     color.fol
  - "The cup is blue." after red: a thing has one color, so two are two
    hypotheses ("wait. the cup is red or blue?"); Folly asks; the next
    "The cup is blue." settles it                                           color.fol
  - "The cup is not red." takes red away                                   color.fol
  - "What color is the cup?" "Is the ball red?" answered from what she
    knows; if not known: "I do not know"                                   color.fol
  - --room draws a thing with its properties ("big cup").
  Kinds of property are in lang/properties.txt, not in code.

- 2026-12-19 v1.4 Relations compose; no invented direction. Reported by
  example (--verify, nineteen examples say what their .out says).
  Can be read now:
  - "The cup is in the box. The box is in the room." then
    "Folly: Is the cup in the room?" -> yes: cup in box in room         chain.fol
  - "The cup is in the room." after that -> "I know it", no new edge       chain.fol
  - "Is the dog near the box?" after dog near cat, cat near box: near does
    not compose, so "I do not know"                                       chain.fol
  - --space shows "?" for a thing whose direction from Folly was never
    told. "The box is in front of you." makes it, and what is in it, known chain.fol
  Which relations compose is in lang/relations.txt, not in code.

- 2026-12-19 v1.3 Where am I? Guess from the talk, then ask. Reported by
  example (--verify, eighteen examples say what their .out says).
  Can be read now:
  - "The teacher is by the desk. The bell is in the classroom." nobody says
    where: Folly weighs "school" and asks "Is this a school?"           guess.fol
  - She also asks "Where is the desk?": a thing used as an anchor but
    never placed is not made up, it is asked (only while she pictures a room) guess.fol
  - "This is a house." she can expect a door, a window; the room shows
    them dashed (expect). "This is not a school." takes the guess away    where.fol
  What a place is expected to hold is in lang/places.txt, not in code.

- 2026-12-19 v1.2 The room from sentences, and from a diagram. Folly is the
  origin and faces front. Reported by example (--verify, sixteen examples
  say what their .out says). Can be read now:
  - "The cup is on the table. The cat is under the table."  up and down   room.fol
  - "The lamp is in front of me. The bag is behind you."    me = who speaks,
    you = Folly (the origin)                                              room.fol
  - "The tree is there." far from Folly; "here" is near her               room.fol
  - A Mermaid diagram becomes places: --from-mermaid room.mmd (A -->|on| B)
    and the room is drawn back: --room. Same relations both ways.
  "here, there, front, behind, left, right, above, below, near, far" are
  small words now (words.txt # place), no longer asked about.

- 2026-12-19 v1.1 More irregular forms (met, got, made, won, lost, ate,
  ran, wrote, and the -n forms: seen, given, gone). forms.fol is the
  example: "We met in the park." no longer asks about "met". Herons is
  heron when "a heron" was already said.
  Verified: --verify, all fifteen examples same.

- 2026-12-19 v1.0 English grammar is the room's grammar.
  Prepositions place things (flowers on the table, book in the bag;
  the thing sits by its anchor). Word forms by rule: rains/rained
  are rain, flowers are flower; saw/gave/went are the irregular few.
  One long word stays one word. grammar.fol is the example;
  flowers/rain/space .out changed (known forms no longer margin).
  Verified: --verify, all fourteen examples same.

- 2026-12-19 v0.9 No word is a thing by a list in the code.
  Seed things and people come from the # things / # people sections
  of words.txt. A new word becomes a thing by how it is used:
  the shogi club, after school, in the club room, give you flowers.
  A word never used like a thing stays air (win is a verb, so its
  links went away; modal/shogi/topic .out changed for that).
  Verified: --verify, all thirteen examples same.

- 2026-12-19 v0.8 A meaning is a tag on a bundle of scenes.
  game -> board game is more exact; board game -> video game is
  another branch, kept as candidates and asked. "Not a video game"
  after board game is no clash. A long meaning is kept whole, not
  cut at four words. branch.fol is the example; modal.out changed
  (a denial no longer leaves the denied word in the margin).
  Verified: --verify, all thirteen examples same.

- 2026-12-19 v0.7 Coordinates are the cognitive space. A place is
  kept in state, not recomputed from links. Near: in the scene, used,
  learned, recalled, kept by feeling. Far: not used, drifts out in
  sleep. Margin waits at the edge. Air has no place. A person who
  speaks is in the room. --space shows the room; space.fol is the
  example. Verified: --verify, all twelve examples same; six nights
  drift things far; restart keeps the same room.

- 2026-12-19 v0.6 Say what it is not. Reported by example (--verify, all
  eleven examples say what their .out says). Can be read now:
  - "Shogi is not a game." after "Shogi is a game." is not believed at
    once and not ignored: "wait", then Folly asks "Is shogi a game?"      negate.fol
  - "Shogi is not a game." as the answer: the word goes back to the margin
    ("I do not know what it is now") and Folly asks again                  negate.fol
  - "Judo is not a game." about an unknown word is kept; a later
    "Judo is a game." is not learned silently, Folly asks first            negate.fol

- 2026-12-18 Language v0.1 and v0.2 made. Repository laid out:
  README, assets/icon.png, dev/, lang/ with examples.
  All six examples run.
- 2026-12-19 v0.5 Forget well. Reported by example (python3 lang/foliage.py
  --verify, all ten examples say what their .out says).
  Can be read now:
  - "Shogi is a board game." (many-word meaning; more exact than "game")   meaning.fol
  - "Shogi is a game. We play it in the club." (two sentences, one line)   meaning.fol, shogi.fol
  - "I want to win at shogi tomorrow." kept as a wish                       modal.fol
  - "If I win, I may go home." kept as one way, and a maybe               modal.fol
  - "I do not go today because I am tired." kept as not-so, with a reason  modal.fol, rain.fol
  - "Shogi is a game." then "Shogi is a sport." then "Folly: Is shogi a
    game or a sport?" then "Shogi is a game." settles it                  settle.fol
  - A word used every day stays; one not used fades (night 5), a word from
    a scene with feeling is still in the head at night 6; a word seen once
    slips out of the margin (night 6)                                              fade.fol
  - "By the way, about chess." brings back the word, what it thought
    before, and the scene: the feeling stays after the lines fade        fade.fol, settle.fol
  Cannot be read yet: see OPEN (negative teaching, word forms).
  Changed on the way: lines are now read sentence by sentence, so the
  typhoon scene no longer links "typhoon" with "school" (two sentences).
