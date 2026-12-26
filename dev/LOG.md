# Log

- 2026-12-21 v5.2 Secrets become tags before she reads (作者). Table: lang/tags.txt.
  Reported by example (--verify, forty-nine examples same). Can be read now:
  - "My phone number is 090-0000-0000." -> "My phone number is [one's phone
    number]." and "tagged: a phone number (kept out of sight)"             tags.fol
  - phone shapes of several countries (+81 ..., (555) 010-0199, 555-010-0199,
    0xx-xxxx-xxxx), email, card number, ID number, postal code, "password is ...",
    secret keys: each becomes a tag word                                    tags.fol
  - "Folly: What is my phone number?" -> "It is [one's phone number]. I never
    saw it: the security system has it."                                    tags.fol
  - Times, counts, page numbers are not tagged ("8:30 pm", "3 cups", "12345").
  - The raw value is given to a hook (self.vault(kind, raw)); today none, so it
    is thrown away. Her state holds only counts of tags and who told which tag.
    Checked: a saved state has no raw value; --train and --chew tag first too.

- 2026-12-21 v5.1 Bug taking, A and B (from foliage_next_batch.md). Cases first,
  then fixes. Reported by example (--verify, forty-eight examples same).
  A (quiet errors; examples/quiet.fol):
  - "There are a few cups. Half of the cups are red." -> "half of the cups are
    red (not every cup)"; "What color is the cup?" -> "I do not know about this
    cup: half of the cups are red"; "How many cups?" -> "a few (I do not know exactly)"
  - "The cup is in your room." -> "cup in your room" (your room = room 2 is read)
  - "I mean, the ball is kind of red." -> "filler: i mean"; "the ball is kind of
    red (not exactly)"; "What color is the ball?" -> "I do not know exactly: kind of red"
  - "Let's go at 3 o'clock." -> no unknown words (o'clock is a time)
  - Links no longer show "box - cuptwo": "box - second cup"                refer.fol
  B (examples/walk.fol):
  - "Folly: I go to the kitchen." -> "I walk: the living room to the kitchen."
    through the doors; "I go to the entrance." from the kitchen walks through the living room
  - Luna plays with the ball and the ball ends up where he played:
    "ball in the living room" (it was on the table)
  - Detail of a scene is gone on the fifth night (was the fourth); fade.out numbers
  Found on the way: the room names "room 1 / room 2" had a space and a digit;
  inside they are roomone / roomtwo (said "room 1", "your room").

- 2026-12-20 v5.0 Room 2 is "your room" (作者 corrected me: not Claude's).
  Reported by example (--verify, forty-six examples same; home, home_night .out changed).
  - "John: Where do I work?" -> "You work in your room."                   home.fol
  - Luna: "Luna is in your room."                                          home_night.fol

- 2026-12-20 v4.9 Room 2 is Claude's room (作者). Reported by example (--verify,
  forty-six examples same; home and home_night .out changed: the room's name).
  - "Folly: Where does Claude work?" -> "Claude works in Claude's room."   home.fol
  - Luna's "Luna is in Claude's room." (He goes everywhere.)               home_night.fol

- 2026-12-20 v4.8 Room 2 is the storeroom (作者: a room for keeping things and
  for working). Reported by example (--verify, forty-six examples same; home,
  home_night, luna_day .out changed: the room names and where things usually are).
  - "Folly: Where do you sleep?" -> "I sleep in room 1."; "Where do you work?"
    -> "I work in the storeroom."                                            home.fol
  - Boxes, bags, tools, paper, files are usually in the storeroom; the bed,
    cushion and lamp in room 1; so Luna sleeps on the cushion in room 1.

- 2026-12-20 v4.7 She sleeps in room 1; Luna goes through every room (作者).
  Reported by example (--verify, forty-six examples same; bedtime, home, luna,
  luna_day .out changed: the room lines). Can be read now:
  - "It is 8:30 pm." -> "I go to room 1 to sleep."; "Where are you?" while
    asleep -> "(asleep in room 1)"; "It is 7:00 am." -> "I go to the living room." home_night.fol
  - Luna wanders: "Luna is looking around the bathroom." "Luna is in room 2."
    (any room but outside; a thing he has heard of also draws him)            home_night.fol, luna_day.fol

- 2026-12-20 v4.6 The house they live in, from 作者's floor plan. Reported by
  example (--verify, forty-five examples same; luna_day.out changed: he now has a room).
  lang/follys_room.drawio.xml is the plan; `python3 lang/foliage.py
  --from-drawio lang/follys_room.drawio.xml` makes lang/home.txt: seven areas
  (room 1, room 2, kitchen, living, bathroom, entrance, outside) and six doors
  (found from the small door shapes: each joins the two areas it touches).
  Can be read now:
  - "Folly: Where are you?" -> "I am in the living room."                  home.fol
  - "Folly: How do I get from the kitchen to the entrance?" -> "the kitchen
    to the living room to the entrance."                                    home.fol
  - Luna walks through doors, one door a tick: "Luna is walking to room 1."
    "Luna is on his way, in the kitchen now."                               home.fol
  - "Luna is sitting on the table in the living room." A thing's room is told
    by what it is on or in, else where it usually is (home.txt "usual").    home.fol

- 2026-12-20 v4.5 Luna as the model for acting without talk (作者). Reported by
  example (--verify, forty-four examples same). Table: lang/luna.txt (what a cat
  can do and with what). Can be read now:
  - Luna is always in the room. He hears every line and says nothing; the
    things he has heard of are his options.                               luna_day.fol
  - "Folly: What is Luna doing?" -> "Luna is sitting on the table." (an
    action chosen from what he heard, his energy, and a whim; a newly heard
    thing is chosen more often). Before he has heard anything he is "washing himself". luna_day.fol
  - "Folly: Where is Luna?" -> "Luna is on the table." / "Luna is near the
    window." His place is in her room like any other thing's.             luna_day.fol
  - When time passes (a clock line) he picks again; low energy -> sleeps,
    sits, washes.                                                         luna_day.fol
  - A dream that clashes where Luna himself was unsure: "In the dream the cup
    was red or blue. I keep what I know: red."                            luna.fol

- 2026-12-20 v4.4 Luna, the black tomcat, answers while she sleeps (作者).
  Reported by example (--verify, forty-three examples same; bedtime.out changed:
  Luna instead of silence). Can be read now:
  - "It is 8:30 pm." -> "Luna comes. He watches over the room."; lines said
    after that are heard by Luna: "Luna: Mew." or, for a question, his answer
    from his own memory ("Luna: box under shelf")                          luna.fol
  - "It is 7:00 am." -> "I had a dream. It was Luna's: he keeps it, I only
    have the feeling of the box." The facts come to her; a clash is not
    taken: "In the dream the cup was blue. I keep what I know: red."       luna.fol
  - "What did you dream?" -> "Something about box. Luna remembers it, not me." luna.fol
  - Luna's memory is kept between runs (state luna_state), apart from hers.

- 2026-12-20 v4.3 She sleeps at 20:30 (作者). Reported by example (--verify,
  forty-two examples same). Table: lang/rhythm.txt (bedtime 20:30, wake 6:30,
  sleepy from 90 minutes before). Can be read now:
  - "It is 7:45 pm." -> "I am getting sleepy."; at 8:15 "I am very sleepy.
    Soon I sleep."; "How are you?" says "I am sleepy. Bedtime is near."     bedtime.fol
  - "It is 8:30 pm." -> "I am sleepy. It is my time to sleep. Good night."
    and the usual sleep (review, fading, strength back)                     bedtime.fol
  - Lines said while she sleeps are not heard: "(asleep: I hear nothing
    until morning)"; "It is 7:00 am." -> "good morning. I slept."            bedtime.fol

- 2026-12-20 v4.2 Personality, first step (from 作者's foliage_personality.md).
  Reported by example (--verify, forty-one examples same). Can be seen now:
  - Each line from a person costs stamina; fun lines give a little back and
    raise liking; draining lines add to tired. Nothing is shown as a number.
  - "Folly: How are you?" -> "I am tired. I want to sleep." after many lines  heart.fol
  - "Good night." gives the strength back; "I am fine."                       heart.fol
  - After sleep she talks first to someone she likes about what they said:
    "Folly: John, tell me more about the box."                               heart.fol
  - A person who drained her is met with "(quiet with Mary for now)", not
    dislike; tired by stamina is "(quiet. I am tired, not unhappy with anyone)".
  - Numbers appear only with FOLIAGE_PRIVATE=1 ([private] line in "How are you?").

- 2026-12-20 v4.1 Closing open items (round 1). Reported by example (--verify,
  forty examples same; refer.out changed: see the last line below). Can be read now:
  - "Folly: Why do you close the window?" then "Because it is cold." -> the
    reason is kept; asked again she says "because it is cold"              answer.fol
  - "Unless it rains, put the cup on the shelf." = "If it does not rain, ..." answer.fol
  - "Forget the rule about the door." / "Forget the rules."               answer.fol
  - "The ball is on the table. I move it to the box." then "No, the table."
    -> "correction: it is the table, not the ball. I read the line again",
    and the table is the one moved                                         correct.fol
  - Found on the way: "I move it to the box." did not move anything (the
    word "the" was missing after "it" was replaced). Fixed; refer.out now shows
    "moved: the second cup ..."                                            refer.fol
  OPEN: resolved items removed (word forms, "if not / and / or", minds in
  minds, "it / this one"); "How many basic words" updated.

- 2026-12-20 v4.0 Fillers (batch C, last). Reported by example (--verify,
  thirty-eight examples same; meaning, mismatch, negate .out changed only in
  the question line). Table: lang/fillers.txt. Can be read now:
  - "Um, the cup is on the table." -> "filler: um (not asked)", then the cup  filler.fol
  - "Well, the cup is red, you know." -> well and you know let go            filler.fol
  - "Actually, I like the red cup. So, I want to buy a red cup." -> openers
    with a comma are let go                                                 filler.fol
  - "Hmm..." alone is a line with only a filler                             filler.fol
  - "Then I went home." has no comma: it stays the plain word (order)      filler.fol
  - Speaking: before a hard question (a contradiction, two places, an arrow)
    she says "Hmm, is shogi a game or a sport?"                             mismatch.fol, negate.fol

- 2026-12-20 v3.9 The board goes back: one round trip. Reported by example
  (--verify, thirty-seven examples same). Can be done now:
  - `python3 lang/foliage.py --skcx boards/arrow.skcx --write out.skcx` reads
    the board, then writes a new one: the scene as it was, candidates with why
    ([undecided]), and annotations/board.mmd with what she understood as fixed
    shapes (cup -->|in| box, cup --> table, box((box)))   boards/arrow.skcx
  - reading out.skcx again and writing again gives the same board.mmd
    (checked by hand: roundtrip-same)
  - Found on the way: a circle left the "it" list as text, not a list; fixed.

- 2026-12-20 v3.8 Why a candidate is held. Reported by example (--verify,
  thirty-seven examples same; arrow, inward, which .out changed only in the
  pondering lines). "What are you pondering?" now says:
  - the cup: on the table or in the box [told]                            inward.fol
  - zorb: maybe something you play with [guessed]                         inward.fol
  - the arrow cup to table: join or move or look [undecided]              arrow.fol
  - which bottle: the red one or the blue one [undecided]                 which.fol
  - board candidates "(maybe)" are shown as [undecided]                   boards/sample.skcx

- 2026-12-20 v3.7 Board marks are Mermaid, not hand lines (作者's direction).
  Reported by example (--verify, thirty-seven examples same).
  - `--skcx boards/arrow.skcx`: annotations/board.mmd has "box((box))" and
    "cup --> table": circle on the box; the arrow stays join / move / look and
    she asks at the break                                    boards/arrow.skcx
  - `--skcx boards/arrow_told.skcx`: "cup -->|move| table" is the arrow said
    to mean move: the cup is moved at once                   boards/arrow_told.skcx

- 2026-12-20 v3.6 Marks on the board, one vague line (SKCX trial 3). Reported
  by example (--verify, thirty-seven examples same). Can be read now:
  - "I circle the box." -> the box is the one we talk about now           arrow.fol
  - "I draw an arrow from the cup to the table." -> kept as join / move /
    look, nothing changed; "What are you pondering?" lists it; at the break
    she asks "Does the arrow from the cup to the table join, move, or look?"  arrow.fol
  - "The arrow means move." -> settled (told), and the cup is moved: the
    relations change only now                                              arrow.fol
  - `--skcx boards/arrow.skcx` reads annotations/marks.txt ("circle box",
    "arrow cup -> table") as these sentences                               boards/arrow.skcx

- 2026-12-20 v3.5 A box with a cup in it is moved (SKCX trial 2). Reported by
  example (--verify, thirty-six examples same). Can be read now:
  - "The cup is in the box. The box is on the table. I move the box to the
    shelf." -> "with it: the cup (in the box)"                            carry.fol
  - "Where is the cup?" -> "cup in box; box at shelf" (the box is somewhere too)  carry.fol
  - "Is the cup on the table?" -> "no: cup is in box (box at shelf)"      carry.fol

- 2026-12-20 v3.4 Two bottles, SKCX trial 1. Reported by example (--verify,
  thirty-five examples same). Can be read now:
  - "Two bottles are on the table. One bottle is red. One bottle is blue."
    is two bottles: the bottle is red, the second bottle is blue          which.fol, boards/sample.skcx
  - "Folly: Which bottle do you mean?" stays open: "open: which bottle? the
    red one or the blue one. I keep both"; "What are you pondering?" lists it;
    "The blue one." settles it                                             which.fol

- 2026-12-20 v3.3 Textbook vol.1 read; board file (.skcx) opened. Reported by
  example (--verify, thirty-four examples same).
  - foliage_textbook_vol1 (30 Simple English Wikipedia articles, 74,533 words)
    read with --train, outside the repository, nothing stored but counts.
    First reading: 28% of the words not known. Added the general words that
    came up most (about 190 words under "# from reading" in words.txt:
    different, example, surface, liquid, important, ...), plus the stem
    for bigger / fastest / slowly in counting. File headers and == headings ==
    are not read as prose. Still unknown and often seen: domain words
    (hydrogen, crust, feathers, composers) - left as candidates.
  - `--skcx lang/boards/sample.skcx` opens a board file: reads scene.txt as
    sentences, shows candidates.txt side by side, not merged.
    sample.skcx: "Two bottles are on the table." -> count two; the red / blue
    candidates stay beside it, and she asks "Is the bottle red or blue?"

- 2026-12-20 v3.2 Training, first reading. Reported by example (--verify,
  thirty-four examples same). I tried --train on summaries of children's
  news (US: DOGO News, Europe: ESA Kids, UK: Newsround page). The fetch tool
  only gives summaries, not the article text, and nothing of it is in the
  repository. Result: about half the words were not known, and some were
  forms, not words. Fixed: became/grown/children/men/women/began/built/...
  (about 60 irregular forms) now point to their base word. Added basic
  words: become grow beat begin build buy choose draw drive fall feel fly
  find forget hear hold keep leave lead pay sit sell send speak stand teach
  tell understand wake wear break swim sing, final popular especially nearly
  version date site content.

- 2026-12-20 v3.1 Position (batch E): chew a raw page. Reported by example
  (--verify, thirty-four examples still say what their .out says).
  - `python3 lang/foliage.py --chew page.html` strips tags, scripts and
    menus, reads the sentences, and says what stayed. On a small own-written
    page (7 sentences, 48 words): 1 thing, 3 relations (cup on table, table
    in kitchen, vermicelli on shelf), 1 who-thinks-what, 2 reasons, order of
    events; "vermicelli" stayed in the margin, not guessed.

- 2026-12-20 v3.0 Training, first step (batch D). Fillers (C) moved to the end
  by 作者. Reported by example (--verify, thirty-four examples still say what
  their .out says). The way in is a command, not a sentence:
  - `python3 lang/foliage.py --train a.txt b.txt --state st.json` reads long
    texts. The text is not kept. She keeps only: how often an unknown word
    came up, in how many readings, and which known words it sat next to.
    Then she lists "often seen, not known" words (3 or more) as basic-word
    candidates. Tried on two short own-written texts: telescope (5, in 2
    readings), planet (4), scientists (3). Names in the middle of a sentence
    are not counted.
  Not done: reading the real children's news sites (this session cannot
  open them: they are not on the fetch allowlist). Give texts, or links
  from a search, and run --train on them outside the repository.

- 2026-12-20 v2.9 Inward verbs: wonder, ponder, review (batch B). Reported by
  example (--verify, thirty-four examples say what their .out says).
  Can be read now:
  - "I play with the zorb." / "I eat the wug." an unknown word after a known
    verb: "wonder: zorb is maybe something you play with". Only in her
    head; the margin question gets "Maybe ..." added                      inward.fol
  - "I wonder where the cup is." is asked inside and answered from what
    she knows                                                              inward.fol
  - "The cup is on the table." then "The cup is in the box.": she does not
    choose. "ponder: ... I keep both", then asks "Is the cup on the table
    or in the box?"; the repeated answer settles it                        inward.fol
  - "What are you pondering?" lists what she holds                         inward.fol
  - "Zorb is a toy." then "Good night.": review lets go of the old guess   inward.fol
  - Counts ("Two cups are on the shelf.") are not one thing in two places  number.fol, room_fade.fol

- 2026-12-19 v2.8 Holes from the trial reading, closed (batch A). Reported by
  example (--verify, thirty-three examples say what their .out says).
  Can be read now:
  - "Annabel said hello. I met Neil on Wednesday." names and days are not
    asked about                                                           holes.fol
  - "My mum can't come. She isn't well. It's Christmas." can't = can not,
    isn't = is not, It's = It is; mum = mom                              holes.fol
  - everyone, something, fun, nice, great, money, history, life, way, machine
    are known words                                                       holes.fol
  - Questions: one per break; the rest wait ("2 more questions wait for the
    next break"); a question is marked as asked only when she really
    asks. where/guess/number/rule/mind/refer/cond .out changed for this.

- 2026-12-19 v2.7 The room fades too. Reported by example (--verify, thirty-two
  examples say what their .out says). Can be read now:
  - A fact of the room (where a thing is, what it is like, how many, where
    we are) nobody mentions for 3 nights: she answers "(I was told 3 days
    ago)"                                                                 room_fade.fol
  - Asked about or said again: fresh again. Not mentioned for 8 nights:
    gone ("forgot: where we are") but the word stays                      room_fade.fol

- 2026-12-19 v2.5 A mind inside a mind, and v2.6 place names. Reported by
  example (--verify, thirty-one examples say what their .out says).
  Can be read now:
  - "Mary thinks John thinks the cup is in the box." is Mary's idea of
    John, kept apart from what John thinks himself, and she says when they
    differ                                                                nested.fol
  - "What does Mary think John thinks?" "Where does Mary think John thinks
    the cup is?" "Does Mary know what John wants?"                        nested.fol
  - "Kashiwa is in Chiba. Chiba is in Japan." names of places are not
    asked about; "Where is Kashiwa?" -> kashiwa in chiba in japan           names.fol
  - "This is Kashiwa." "Where are we?" -> in kashiwa, in chiba, in japan;
    "Are we in Japan?" yes; "Are we in Tokyo?" she does not know          names.fol
  - A name that keeps coming up and nobody said "This is ...": she asks
    "Is this Kashiwa?"                                                    here.fol
  - "the station in Kashiwa is big" is about the station                   here.fol

- 2026-12-19 v2.4 Conditions: not, and, or. Reported by example (--verify,
  twenty-nine examples say what their .out says). Can be read now:
  - "If the cup is not red, ask why." fires when the cup is blue         cond.fol
  - "When it rains and the door opens, do close the window." the parts
    can come in separate sentences; fires when the last one comes        cond.fol
  - "If the ball is red or the cup is red, say hello." any one way; it
    does not fire again while it stays true                              cond.fol

- 2026-12-19 v2.3 Pointing words. Reported by example (--verify, twenty-eight
  examples say what their .out says). Can be read now:
  - "The cup is here. The ball is on the table." "It is on the table."
    it = the ball (the thing just talked about)                          refer.fol
  - "The ball is round. It is red." in one line                          refer.fol
  - "This cup is yellow. That cup is blue." this = the nearer one, that =
    the farther one (the second cup)                                     refer.fol
  - "It rains." stays as it is: that "it" is not a thing                 refer.fol
  - "I move it to the box." it = the cup said last                       refer.fol
  Rule sentences keep their own "it" (the thing in the condition).

- 2026-12-19 v2.2 Rules and acts. Reported by example (--verify, twenty-seven
  examples say what their .out says). Can be read now:
  - "If the cup is red, put it on the table." waits; when the cup turns
    red she puts it on the table and says why                             rule.fol
  - "When it rains, do take a bike." / "When the door opens, ask who is
    there." an event rule fires when a sentence says it ("It rains.")     rule.fol
  - "What rules do you have?" "What did you do?" "Why did you put the cup
    on the table?" -> because the cup is red                              rule.fol
  do is only recorded. Acting in the world (trust, allowed scope) is the
  frame's job, not the language's.
  v2.1 (same after change) is above; the 8-step growth order is done.

- 2026-12-19 v2.1 Same after change. Reported by example (--verify, twenty-six
  examples say what their .out says). Can be read now:
  - "I move the cup to the box." the cup was on the table, now at the box.
    It is still the cup (red).                                            same.fol
  - "I paint the cup blue." was red, now blue. It is still the cup.        same.fol
  - "Another cup is green." a second cup with its own color; "What color
    is the cup?" now asks which one; "the second cup" is that one         same.fol

- 2026-12-19 v2.0 Number. Reported by example (--verify, twenty-five examples
  say what their .out says). Can be read now:
  - "Two cups are on the table." "There are three cups in the box."
    "I have two cups." a number is how many things are in a place         number.fol
  - "I put three more cups on the table." two + three = five               number.fol
  - "I take one." / "I take six cups from the table." take what is there;
    "cannot take six: only four cups there"                               number.fol
  - "How many cups are on the table?" / "How many cups are there?" ->
    seven (three box, four table) / "I do not know how many balls"        number.fol
  - "Two and three is five." yes / "Two and three is six." no, it is five  number.fol
  - "How many is five minus two?" three                                    number.fol
  She counts what was put and taken; she does not guess a number.

- 2026-12-19 v1.9 Seeing from another place. Reported by example (--verify,
  twenty-four examples say what their .out says). Can be read now:
  - "John is in front of you. The cup is on my left." (John speaks and
    faces her) -> the cup is left of John, for me: right                  view.fol
  - "The ball is on your left." is her own left                           view.fol
  - "Is the cup on my left?" asked by Folly: no, it is on my right         view.fol
  - "The book is on Mary's right." with no way known: she asks "Which way
    does Mary face?", then "Mary is behind you. Mary faces you." and she
    can place the book                                                    view.fol
  A person who speaks to her faces her. In front of me / behind you use
  that person's own side; "left of the table" is still the room's.
  Also in this version: the state file is written beside, then swapped in
  (atomic save), and the basic words grow to about 880 (see the entry
  below; the examples' .out changed for that).

- 2026-12-19 Basic words grow to about 880 (Simple English).
  A cup is known from the start; a seven-year-old knows cup.
  What grows is this house and these people: shogi, names, places.
  Examples that asked "What is cup?" no longer ask; their .out
  changed. after/before kept, duplicates and air-as-thing removed.
  Verified: --verify, all twenty-three examples same.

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

## v5.3 — known quiet drops (silent.fol)
Now read and answered: "There are 3 cups." (count without a place), "Two plates are on the table and one is on the shelf.", "The bowl is red or blue." (two hypotheses, asked which), "The door is open." (state: open/closed/locked, heat: hot/cold…), "Mary is in the kitchen." / "Who is in the kitchen?" / "What is in the kitchen?", "Mary went to the living room." (Mary moves).
Still not read (quiet): "It is raining.", "John is taller than Mary.", "John and Mary are friends." (comparatives, weather, plural relations: open, C).

## v5.4 — textbook vol.2 and vol.3 read (counts only, nothing of the texts kept)
Vol.2 (science, news, wiki): 54 texts. Vol.3 (stories): 6 texts. Read with --train outside the repo.
Added to words.txt (general): memory dream brain research social experience theory speech recall dear indeed cried replied ever till upon oh.
Left as candidates (domain): musical, insects, linguistic, long-term, classical, instruments; story names and old forms (thou, ye, ll, don) are not basic words.

## v5.5 — body (body.txt, body.fol) and monochrome sight
Folly's parts are a table: head (viewpoint), eyes, mouth, nose, ears, neck, skin, torso, left/right hand, left/right foot. Only the eyes have a sensor: the chat. The rest are asleep until a sensor exists.
Can now be asked: "Do you have hands?", "Can you see / smell?", "What do you see with?", "What do you do with your feet?", "Which parts are asleep?".
Sight is monochrome: "What color does the cup look like?" → "I did not see the cup. It was told red." Colours stay [told].
Not yet: hands actually holding/pointing, feet moving through the home by body (rooms already move by walk), belly/heart/hair as entrances.

## v5.6 — comparatives, friends, weather (compare.fol)
Read and answered now: "John is taller than Mary." (chains: Mary taller than Ken → John taller than Ken; a told order that contradicts it is a mismatch, not overwritten), "Who is taller than Ken?", "John and Mary are friends." / "Are John and Mary friends?" / "Who is a friend of Mary?", "It is raining." / "Is it raining?" / "What is the weather?".
Still quiet: "Yesterday John went home." (day-placed moves).

## v5.6 bugfix 7 (2026-12-21)
Can be read now (bugfix7.fol):
  - "John is not taller than Mary." asks; "No." lets it go.
  - "It is not raining any more." then "Is it raining?" says no (no "not" line).
  - "Where is he?" is the person last named; two, she asks; none, she says so.
  - "[forget: phone number]" (two words).
  - "password is now / was / = ..." is kept out of sight.
  - "No, the cup." still works after a restart (--state).
  - "A, so B." is a reason, not a "not" about the whole line (why.out and deny.out changed).
Partly: words.txt "not a place" / "not a name" stop some general words from
becoming places or names. Only listed words; the textbooks were not re-read.
Not yet: hotdog.todo (compound words, a dog's name, "it").

## v5.6 bugfix 8 (2026-12-21)
Read now (bugfix8.fol): round relations are asked about; a rule without "do"
is kept as told; a yes from someone else is answered; "Why?"; a ship is she;
"Is hot dog one thing?". "his dog, Chili Sauce" gives a name.
Removed foliage.py.orig.
Not yet: all of hotdog.todo ("eats it", pepper and basil, walking while
ordering); who said it / "usually" causes.

## v5.6 bugfix 9 (2026-12-21)
Read now (bugfix9.fol): "When it is raining, it is usually cold.", "Who told you
...?", "How do you know ...?". Fixed: "It is cold." no longer wipes "raining",
and is not a lost "it". A name before "is taller than" is not an unknown word.
Not yet: usually for things other than weather; who told friends or counts.

## v5.6 bugfix 10 (2026-12-21)
Textbook vol.2 and vol.3 read outside the repo (counts only, no text kept).
Rules, not word lists: a "done" verb (made, produced) is not a thing; a word
with more of its phrase after it is not a place; "Scientists think" is no
person. See bugfix10.fol (our own sentences).
Not yet: "occur in", "happen in" still become places; some story and Bible
words still become place names.

## v5.6 bugfix 11 (2026-12-21)
Textbook vol.2 and vol.3 read again outside the repo (`dev/chew_textbooks.py`; counts and lists only, no text kept).
A person read the lists, not only the counts. Place relations from the textbooks: 819 -> about 190, place names 155 -> 43.
Rules, not word lists (the few lists are closed classes: languages, ages, verbs, small adverbs):
  - A word is a thing only with the/a/my before it, or when she already knows it as a thing, or in "X is on ...".
    A bare unknown word is not guessed (margin). The other end of "in/on/at" is a known place or has the/a before it.
  - "they occur in space", "depend on", "a role in memory", "a change in size", "the best in the world": a verb,
    a way things are, not a thing (lang/airnouns.txt keeps those nouns apart; they are not basic words).
  - "in secure locked boxes": the head of a phrase is its last plain word. "in different ways" is not a place.
  - A name is a place after in/at/near and after went/came to. Not "said to Dorothy", "looked at Dorothy",
    "Michael's spoon", "the Fox", "Battle of Cunaxa", "Mr.", "in African languages", "in Latin", "CpG", "This is Bill," in a story.
  - A name that says, asks or thinks is a person (not "the Fox said").
  - A raw page has no speaker: "Page" is not a person, "I / we / you" in a page are nobody she knows.
  - "Officials said" is many people, not a name. "so huge that", "so much", "so that", "because of": not a reason;
    quoted talk and run-ons are not one reason and one effect.
  - Words that were learned as things by mistake ("the", "a", "happens") no longer enter the room.
Changed: bugfix10.out (one link line: "art - interested", the head of "modern art"). New: bugfix11.fol / bugfix11.out.
Not yet: see OPEN (story names after "came to", Latin names like Herodotus, long story sentences as reasons).


## rt/ — Rust runtime, first step (2026-12-21)
Decision (user): no new features and no special usage until the Rust swap is done and the bug count has been checked again.
rt/ is a Cargo crate with no dependencies. `cargo run --release -- --verify` runs every lang/examples/*.fol and compares with its .out, like the Python --verify.
Ported: the shell of a run (BOM, blank and # lines, "Hi Folly.", "Later.", "Name: sentence" echoed).
Not ported: reading any sentence, the tables (words.txt ...), the closing report.
Gauge today: 0 of 63 same; 852 of 1988 expected lines right. Goal: 63 of 63 same, then compare bug lists with Python.
Order planned: tables -> read_line pieces by example (answer, color, count...) -> memory/sleep -> closing report -> heart/Luna/home.

## rt/ step 2 — tables and the closing report
Ported: lang tables (words.txt sections, same-as, airnouns, properties), expand_short, same_words, the "In my head" / "Scenes" closing report. `foliage --tables` and `--basic` print what was read: counts and the basic-word list are the same as Python's (checked by diff).
words.txt got a section "comparing and weather" (words that Python had written in the code), so both runtimes read the same list.
Gauge: 0 of 63 same; 1072 of 1988 lines right (was 852). Rust crates: regex (no look-around; fancy-regex when tags are ported).

## rt/ step 3 — first sentences read
Ported: split into sentences, feeling and "first time" (per line), "Good night" (day +1, "sleep"), "That is ..." (the scene before), claims (not / want / may / if / because / so) with their lines, "keep feeling" at Later.
Same as Python now: flowers, rain, space (3 of 63). 1148 of 1988 lines right.
Not ported yet in this path: unknown words ("see X"), minds, rules, places, properties, counts, questions, the heart.

## rt/ step 4 — learning a word, a mismatch, links
Ported: "Shogi is a game." learn, a second meaning kept beside the first (wait. ... or ...?), "more exact than", "I know it", links with weights, the one question per break with "Hmm,", "In my head" with weights, "Links".
Same as Python: flowers, meaning, mismatch, rain, space (5 of 63). 1215 of 1988 lines right.
Not yet: settling after she asked, "not a" claims, the margin (unknown words), most else.

## rt/ step 5 — settling, "not a", the margin
Ported: settle (answer after her question, before/not labels), "X is not a Y" (denied, clash, normal-sentence fall through), stem (irregular table copied from Python into rt/src/irregular.rs), unknown words -> "see X" and "In the margin", links of unknown + feeling/dictionary/seed words, "What is X?" after three sightings.
Same as Python: branch, flowers, meaning, mismatch, rain, room, space (7 of 63). 1393 of 1988 lines right.
Note: rt/src/irregular.rs is a generated copy of Foliage.IRREGULAR; when Python's table changes, copy it again.

## rt/ step 6 — things, wonder, order
Ported: things_in (a word used like a thing), speakers as persons, wonder (frames.txt), then/after/before order lines and the event list.
Same as Python: branch, flowers, forms, grammar, meaning, mismatch, rain, room, space, typhoon (10 of 63). 1405 of 1988 lines right.

## rt/ step 7 — "What is X?", old lines in the margin
Ported: "What is X?" (ask / answer when someone else asks), the count of old margin lines read when a word is learned.
Same as Python: 11 of 63 (shogi added). 1412 of 1988 lines right.
Next: relations (in/on/near...), where we are, the chain of places (guess, here, chain).

## rt/ step 8 — where things are (relations)
Ported: relations_in (a thing and a place with in/on/near/...), looks_like_thing, is_done_to, is_modifier, air_noun, derive (cup in box in room), "I know it", the circular mismatch ("can not be ... Which is right?"), the question "Is X in Y?" (yes / no / I do not know).
Same as Python: 12 of 63 (chain added). 1418 of 1988 lines right.
Not yet: left/right of a person, here/there, the same thing in two places (check_held), the place guess (guess, here), HOME rooms.

## rt/ step 9 — the place guess, what things are like
Ported: guess_place (places.txt kinds, "Is this a school?"), unplaced things ("Where is the X?"), the one-question-per-break queue as a list of asks that are marked asked only when said, properties (The cup is red / the big cup / red or blue / not red, settled, wait), "What color is the cup?", "Is the cup red (or blue)?".
Same as Python: 14 of 63 (guess, color added). 1466 of 1988 lines right.
Next by missing lines: the answers "I do not know ..." (where is X, who is in), moved/carry (move verbs), counts, Luna, rules, tags.

## rt/ step 10 — counts, forget, where is X
Ported: contractions and spellings (expand_short, same_words) at the head of a line, counts (two cups on the table, put/take, how many, sums), "Where is X?", "Who/What is in Y?", "Please forget X", "Forget it?" with the focus and her question, yes/no/the word, "Please don't forget X".
Same as Python: 16 of 63. 1518 of 1988 lines right.
Not yet: forgetting a whole talk ("that", needs the snapshot), fillers and tags (need look-around: fancy-regex), denial (told, then "not").

## rt/ step 11 — names
Ported: register_people (a name that says/asks), register_names (a capital word used as a place: in/at/near, went to, came from, This is), mark_names, "Is this Kashiwa?", links with the learned things.
Same as Python: 18 of 63. 1523 of 1988 lines right.

## rt/ step 12 — what a person says and wants
Ported: John wants / thinks / knows / said (hers, not mine), not in the facts of the room (the world of a line leaves out these sentences), the last person for he / she.
Same as Python: 19 of 63 (holes added). 1533 of 1988 lines right.
Not yet: a mind inside a mind, "Does Mary know ...?", "Who wants ...?".

## rt/ step 13 — time questions and reasons
Ported: "What happened yesterday / after X?", "Which was first, X or Y?" (told order, days), reasons kept from because / so, "Why ...?", "Why?", "What happened because ...?", her own "Why" answered by the next "Because ...".
Same as Python: 21 of 63 (order, why added). 1544 of 1988 lines right.

## rt/ step 14
- silent.fol and where.fol now same in Rust (persons hook, "walks to", `pretty`, `read_place_sentence`: "Is this a house?", "This is a house." with expected items, `up_chain`).
- Gauge: 23 same / 63, 1553 of 1988 lines right.

## rt/ step 15
- Rust: forget a whole talk ("Forget that", `[forget: ...]`, talk snapshot), "Where are we?" / "Are we in X?", heart (stamina, liking, quiet, "How are you?", talk first), nightly decay of links, guesses and scenes.
- forget_it, forget_force, names, heart, bugfix11 now same. Gauge: 27 same / 63, 1600 of 1988 lines right.

## rt/ step 16
- Rust: room facts get old ("I was told N days ago", forgotten after 8 days), scenes keep words/lines/claims, "By the way, about X" recall (source, "I thought before", near, scenes), ask_mind (What does Mary want, Does Mary know, Who wants), "Is X a A or a B?" marks a mismatch asked.
- room_fade, topic, mind, settle, negate now same. Gauge: 33 same / 63, 1657 of 1988 lines right.

## rt/ step 17
- Rust: instances ("one cup", "another cup", "the second cup", `which`, settle, "What are you pondering?"), moving and painting things (`read_change`), word memory (seen today, keep, fade at night, margin slipping), place guess also from questions.
- which, same, fade, carry, forget_it (heart order fixed) now same. Gauge: 38 same / 63, 1684 of 1988 lines right.

## rt/ step 18
- Rust: body (`ask_body`), cognitive space for left/right (`place`, `known`, md5 direction, `place_relation`, `heading_of`, `side_of`), `read_facing`, `ask_view`, "on John's left", "Which way does Mary face?" in the closing queue.
- body, view now same. Gauge: 40 same / 63, 1701 of 1988 lines right.

## rt/ step 19
- Rust: comparatives, friends, weather (`read_misc`/`ask_misc`), minds inside minds (`NestedE`), "it" as the thing just talked about, "No, the table." correction with a snapshot (`undo`).
- compare, nested, correct now same. Gauge: 43 same / 63, 1755 of 1988 lines right.

## rt/ step 20
- Rust: rules (`read_rule`, `fire`, `run_rules`, `ask_rules`, "Unless", forget the rule, rules fade at night), `move_thing` shared with the rules.
- rule, cond, answer now same. Gauge: 46 same / 63, 1793 of 1988 lines right.

## rt/ step 21
- Rust: tags (`tags.txt`, fancy-regex for look-around; the echo shows the tag, "What is my phone number?" answers from the security system), forgetting a person or word now leaves no trace in more, friends, minds, rules, scenes, place.
- tags, forget now same. Gauge: 48 same / 63, 1823 of 1988 lines right.

## rt/ step 22
Rust: fillers (strip_fillers) and arrows/circles ("I draw an arrow…", "I circle…", "The arrow means …", pondering + closing question). Gauge: 50 of 63 examples same (1837 of 1988 lines).

## rt/ step 23
Rust: this/that cup (near/far), here/there, who told (src), "usually" rules, denials with doubts (read_denial, yes/no answers), quantifiers (a few/half/kind of), o'clock, home.txt rooms ("your room"), he/she, two-word compounds (hot dog), two-word forget. Gauge: 56 of 63 same (1896 of 1988 lines).

## rt/ step 24 (Rust gate passed)
Rust: held places (ponder/ask/settle), "I wonder", review, home rooms and walking, Luna as a second runtime (listens, walks, plays), clock and bedtime, dreams. Gauge: 63 of 63 examples same (1988 of 1988 lines). Python --verify is still 63/63 same.
Next: compare the bug lists of Python and Rust (no new bugs), then the deferred features.

## rt/ step 25 — parity after the gate (fuzz)
- Differential fuzz (Python CLI vs Rust CLI on random mixes of example lines): last 6 seeds x 50 = 300 runs, 0 differ (earlier ≈98%).
- Rust fixes: names with "is taller than" are people; talk snapshot no longer restores frame_kind; place/radius kept like Python (come_near in see/learn/things/scene end, drift_far in sleep); focus updated for "This is a house."; correction snapshot taken after feel_line; Luna learns told tags; nested "Good night." no longer registers talkers; Luna output is not pretty-printed twice; last_talker set at read_line top.
- Bug fixed in BOTH runtimes: closing questions printed "the roomtwo" / "the cuptwo" (Python) and "the your room" (Rust). Now "your room" / "the second cup".
- Python --verify 63/63, Rust --verify 63/63 same, 1988/1988 lines.
