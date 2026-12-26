# Log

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
