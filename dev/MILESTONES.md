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

Next, one at a time:
- More sentence forms, by example (see OPEN: word forms like rains / saw).
- Weight numbers from real conversations:
  what should have stayed, what was fine to fade.
- Rust runtime. It must say the same as every .out.
- Framework: Folly and Luna life rhythm on top.
- v0.3 Links: words seen together get a line with weight.
  Sleep fades lines. Recall lights up neighbours.
- v0.4 Space: words get a place, linked words sit near,
  Folly at the middle, margin at the edge. --space
